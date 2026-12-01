"""maker_control: a PAPER-ONLY limit-order (maker) version of the control bot. Fake money only.

It never sends an order anywhere. It decides where a resting BUY limit order would sit and then
simulates the fill HONESTLY from Polymarket's public trade prints (Data API v2, taker fills):

  * Price: the control model's fair value for the favoured side minus `min_edge`, rounded DOWN to a
    cent, and always at least 1c under the best ask (so it would rest, not cross).
  * A fill counts ONLY when takers SELL that outcome at a price STRICTLY BELOW our limit, after we
    placed it (trade time > placement time + 1 s) and before we cancelled it. A print below our
    price means every bid at our price, ours included, was used up first. Prints AT our price do
    not count (we might be at the back of the queue), and fills via the opposite outcome are
    ignored. The order fills only once such prints add up to our full size (no partial credit).
  * Cancel: when the model's edge at our price drops under `cancel_edge`, when the model flips
    side, and always at `cancel_secs_left` before the window ends. Trades that print before our
    cancel time still fill us, even if the Data API reports them a few seconds late (we keep
    checking for `late_check_sec` after cancelling), so a fill right before a bad move still hurts.
  * Maker fee is 0 (Polymarket makers pay no fee). No maker rebate is counted: a $5 bot is far
    below the $200,000 30-day volume needed for any rebate tier.
"""
from __future__ import annotations

import logging
import math
import time
from types import SimpleNamespace

import config
import polymarket
import strategy

log = logging.getLogger("maker")


def _orders(state: dict) -> dict:
    return state.setdefault("maker_orders", {})


def has_live(state: dict, tf: str) -> bool:
    return any(o.get("tf") == tf and o.get("status") in ("live", "cancelled") for o in _orders(state).values())


def decide(name, v, *, state, books, secs_left, ws, tf, m, p_up, now, spot, ptb, ptb_src, vol):
    """Place / keep / cancel the paper resting order. Always returns a 'skip' Decision; fills happen in check_fills."""
    D = lambda reason, english, **kw: strategy.Decision(name, "skip", reason, english, model_p_up=p_up, **kw)  # noqa: E731
    orders = _orders(state)
    o = orders.get(name)
    if o and int(o.get("ws", 0)) != ws:
        o = None  # an old window's order is only kept for late fill checks; it does not block a new one
    side = "Up" if p_up >= 0.5 else "Down"
    p_side = p_up if side == "Up" else 1.0 - p_up
    if o and o.get("status") == "live":
        p_now = p_up if o["side"] == "Up" else 1.0 - p_up
        edge_now = p_now - float(o["limit"])
        if o["side"] != side or edge_now < float(v.get("cancel_edge", 0.01)) - 1e-12:
            o["status"] = "cancelled"
            o["cancel_ts"] = now
            return D("maker_cancel", f"Cancelled resting {o['side']} bid at {float(o['limit'])*100:.0f}c: model now {p_now:.0%}, edge {edge_now*100:.1f}c "
                                     f"(need {float(v.get('cancel_edge', 0.01))*100:.0f}c).", side=o["side"])
        return D("maker_resting", f"Resting {o['side']} bid for {o['shares']:.2f} sh at {float(o['limit'])*100:.0f}c "
                                  f"({o.get('filled', 0.0):.2f} sh traded through so far); model {p_now:.0%}.", side=o["side"])
    if secs_left < float(v.get("place_min_secs_left", 60)):
        return D("timing", f"New resting orders only with {v.get('place_min_secs_left', 60)}s+ left; {secs_left:.0f}s left.")
    placements = int(o.get("placements", 0)) if o else 0
    if placements >= int(v.get("max_placements", 3)):
        return D("maker_max_placements", f"Already placed {placements} orders this window.")
    book = books.get(side)
    if book is None or book.best_ask is None:
        return D("no_ask", f"Nobody is selling {side}; no reference price to rest under.", side=side)
    ask = float(book.best_ask)
    limit = math.floor((p_side - float(v.get("min_edge", 0.03))) * 100 + 1e-9) / 100.0
    limit = min(limit, round(ask - 0.01, 2))
    if not (float(v.get("min_ask", 0.05)) <= limit <= float(v.get("max_ask", 0.95))):
        return D("ask_band", f"My bid for {side} would be {limit*100:.0f}c, outside {v.get('min_ask')}-{v.get('max_ask')}.", side=side, est_prob=p_side)
    edge = p_side - limit  # maker pays no fee
    stake, shares, note = strategy.size_bet(v, edge, limit)
    if shares + 1e-9 < config.MIN_ORDER_SHARES:
        return D("min_shares", f"${stake:.2f} only buys {shares:.2f} sh at {limit*100:.0f}c; minimum is 5.", side=side, est_prob=p_side)
    tok = (m.token_ids or {}).get(side)
    cond = (m.meta or {}).get("condition_id")
    if not tok or not cond:
        return D("no_ids", "Market ids missing; cannot watch trade prints.", side=side)
    orders[name] = {
        "status": "live", "ws": ws, "tf": tf, "side": side, "token": tok, "cond": cond, "limit": limit, "shares": shares,
        "placed_ts": now, "cancel_ts": None, "filled": 0.0, "seen": [], "placements": placements + 1,
        "slug": m.slug, "title": m.title, "spot": spot, "ptb": ptb, "ptb_src": ptb_src, "vol": vol,
        "p_side": p_side, "p_up": p_up, "market_ask": ask, "note": note,
    }
    log.info("MAKER PLACE [%s] %s %s bid %.2f x %.2f sh (model %.3f, best ask %.2f) %.0fs left", name, tf, side, limit, shares, p_side, ask, secs_left)
    return D("maker_placed", f"Placed a paper resting bid: {side} {shares:.2f} sh at {limit*100:.0f}c (model {p_side:.0%}, best ask {ask*100:.0f}c, "
                             f"edge {edge*100:.1f}c, no fee). Fills only if takers sell below {limit*100:.0f}c.", side=side, est_prob=p_side)


def check_fills(state: dict, variants: dict, now: float, paper_fill) -> None:
    orders = _orders(state)
    for name in list(orders):
        o = orders[name]
        v = variants.get(name)
        wsec = polymarket.window_seconds(o.get("tf", "5m"))
        end = int(o["ws"]) + wsec
        if o.get("status") == "filled" or now > end + 120:
            if now > end + 120:
                del orders[name]
            continue
        if v is None and o.get("status") == "live":  # variant switched off: cancel
            o["status"], o["cancel_ts"] = "cancelled", now
        cut = end - float((v or {}).get("cancel_secs_left", 30))
        if o.get("status") == "live" and now >= cut:
            o["status"], o["cancel_ts"] = "cancelled", cut
        if o.get("status") not in ("live", "cancelled"):
            continue
        final = o.get("status") == "cancelled" and now > float(o["cancel_ts"]) + float((v or {}).get("late_check_sec", 20))
        try:
            trades = polymarket.fetch_recent_trades(o["cond"], limit=500)
        except Exception as exc:  # noqa: BLE001
            log.warning("maker trade fetch failed for %s: %s", name, str(exc)[:200])
            continue
        seen = set(o.get("seen") or [])
        upto = float(o["cancel_ts"]) if o.get("cancel_ts") else now
        for t in trades:
            try:
                if str(t.get("token_id")) != str(o["token"]) or str(t.get("side", "")).upper() != "SELL":
                    continue
                px, sz, ts = float(t["price"]), float(t["size"]), float(t["timestamp"])
            except (KeyError, TypeError, ValueError):
                continue
            if not (px < float(o["limit"]) - 1e-9 and ts > float(o["placed_ts"]) + 1.0 and ts <= upto):
                continue
            key = f"{t.get('transaction_hash')}:{px}:{sz}:{int(ts)}:{t.get('proxy_wallet')}"
            if key in seen:
                continue
            seen.add(key)
            o["filled"] = float(o.get("filled", 0.0)) + sz
        o["seen"] = list(seen)[-400:]
        if float(o.get("filled", 0.0)) + 1e-9 < float(o["shares"]):
            if final:
                o["status"] = "done"  # one last look at late-reported prints happened above
            continue
        if True:
            o["status"] = "filled"
            limit, sh = float(o["limit"]), float(o["shares"])
            notional = sh * limit
            secs_left = end - now
            d = strategy.Decision(
                name, "buy", "ok",
                f"Paper resting bid FILLED: {o['side']} {sh:.2f} sh at {limit*100:.0f}c (takers sold {o['filled']:.1f} sh below our price "
                f"after we placed it). Model said {o['p_side']:.0%} at placement; maker fee $0." + (f" ({o['note']})" if o.get("note") else ""),
                side=o["side"], est_prob=o["p_side"], model_p_up=o["p_up"], market_p_up=None, ask=limit, ask_size=0.0, fee_ps=0.0,
                edge=o["p_side"] - limit, stake=notional, shares=sh, notional=notional, fee=0.0, total_cost=notional, extra={"maker": True},
            )
            mk = SimpleNamespace(slug=o["slug"], title=o["title"])
            paper_fill(state, name, d, mk, int(o["ws"]), secs_left, float(o["spot"]), float(o["ptb"]), o["ptb_src"], float(o["vol"]), o.get("tf", "5m"))
