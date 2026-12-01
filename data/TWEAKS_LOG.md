
## 2026-11-19 — initial XRP fleet (fake money)
- Copied from `sol-paper-bot` (main at da9ecdc, 9 variants: control, model_lead, ride_favorite_80, trend_volume, trend_down, breakdown, down_ride (5m), hourly_ride_down (1h), plus `auto_pick`). `auto_pick` had already landed on SOL's main, so it is included: it follows whichever other 5m variant has the best net P&L over the trailing 6h (needs 5+ settled bets and positive P&L), flat ~$3 stake. See SOL's `tweaks/2026-11-19-auto-pick.md` for the full rules (copied below).
- Swapped the coin: Polymarket slugs `xrp-updown-5m-<unix>` / `xrp-updown-1h-<unix>` (both verified live on the Gamma API; resolution source Chainlink XRP/USD 60s TWAP), Coinbase `XRP-USD`, Kraken `XRPUSD`, Bitstamp `xrpusd` spot feeds.
- Calibration (14 days of Coinbase 1m candles, 2026-11-05..19): XRP realized vol was ~0.64-0.77/yr over the last 14 days (median 2-hour reading 0.64). 5-minute move sd and median |move| are 0.229% / 0.122% (SOL: 0.223% / 0.108%), so the lead gates are 0.055% (5m) and 0.1% (1h) instead of SOL's 0.05% / 0.10%. Trend / momentum / volume thresholds are z-scores or ratios and stay the same.
- Basis noise (our Coinbase price-to-beat proxy vs Polymarket's official priceToBeat) measured on 67 resolved XRP 5m markets: sd 0.024-0.030% of price; set to 0.03%.
- Fill logic unchanged from SOL: paper fills only at the real best ask, only if the best ask level shows enough shares (else `thin_book` skip), 5-share minimum, fee = shares x 0.07 x p x (1-p), $10 hard cap per bet incl. fee.
- Plain-English gap messages now print 4 decimals (XRP price scale).

### (copied unchanged from sol-paper-bot, where it was written; 'SOL' below means the Solana bot)
## 2026-11-19 (about 5:15 PM PT) — add `auto_pick` variant (fake money only)
- Why: the owner asked for a SOL bot that picks the best-performing strategy on its own instead of a fixed approach.
- What: new variant `auto_pick` (5m), its own separate fake account (`trades_auto_pick.csv`). The 8 existing variants are UNCHANGED and keep supplying the scores.
- Rules:
  - Each round it ranks the other 5-minute variants by net fake P&L on bets that settled in the last 6 hours; if nobody qualifies in that window it falls back to since-start.
  - A variant qualifies only with 5+ settled bets and positive P&L; if nobody qualifies, auto_pick sits out.
  - It follows the leader's bets (same side, same moment). If the leader isn't betting it follows the next-ranked qualifier, so it never takes both sides of one window.
  - First pick is taken at once; switching between two qualifiers needs the new one to be best at 2 straight round checks (no flapping). If the leader stops qualifying, it moves to the best qualifier at once.
  - Stake: flat $3 target including fee; when $3 can't buy Polymarket's 5-share minimum (asks of ~60c+) it rounds up to 5 shares, never above $5 total. Hard max $10 unchanged.
  - Every check and every leader switch is logged (`AUTO_PICK CHECK` / `AUTO_PICK SWITCH`) and each switch is appended to `data/week1/auto_pick_switches.csv`. The current pick is in `state.json` (`auto_pick`) and in `heartbeat.json`.
  - `hourly_ride_down` (1h) is not a candidate: auto_pick trades 5m windows only.
- Avoiding BTC `meta` flaws: flat stake (meta scaled stake up after hot streaks, so its biggest losses came right after a leader's best run); a switch needs confirmation; ptb is passed to the copied variant's rules so lead gates really apply (the SOL port of meta_decide forgot it).
- Also: `summarize.py` shows auto_pick's current pick and leaves it out of the "all variants together" total (it only copies others' bets); `scripts/ci_run.sh` saves `auto_pick_switches.csv`.
- Unchanged: end time Nov 23 11:30 AM PT, $10 hard max, no wallet, no real trades.

## 2026-11-19 (about 5:45 PM PT) — auto_pick follows ONLY its current pick (fake money only)
- Change: auto_pick no longer falls back to the next-ranked qualifying variant. If its current pick doesn't bet in a window, auto_pick sits out that window.
- Why: the fallback meant most of its bets copied lower-ranked variants (mostly `control`) instead of the pick it reports.
- Unchanged: 6h net-P&L ranking (since-start fallback), 5+ bets and positive P&L to qualify, two-check rule to switch leaders, flat $3 stake with round-up to the 5-share minimum capped at $5 total, $10 hard max, end time.

## 2026-11-22 (evening, PT) — bankroll_20: $20 fake-money start, $1,000 goal
- Change: added one new variant, `bankroll_20`. It gets its own $20 fake-money balance and tries to turn that into $1,000. It follows ONLY the group's current auto_pick (same 6-hour net-P&L ranking, 5+ settled bets and positive P&L to qualify, two-check rule to switch). Stake is about 20% of cash on hand, rounded up to the 5-share minimum, never more than $10 including the taker fee, and never more than the cash it has left. Balance updates when a bet settles. If the cash can't cover a minimum order it stops (busted) and logs it. If the balance hits $1,000 it records the goal and stops new bets. Balance history is written to `data/week1/bankroll_history.csv`. The results summary shows a `Bankroll: $X of $20 start, goal $1,000, N bets` line.
- Why: give this group a single funded fake-money account with a clear $1,000 target, without changing how the other variants bet or how auto_pick ranks them.
- Unchanged: every other variant, auto_pick's own $3 stake, $10 hard max per bet, fake money only, end time (still Nov 23, 11:30 AM PT).

## 2026-11-22 (evening, PT) — extend the paper run through Monday, Dec 7, 11:30 AM PT
- Change: the hard end time is now Monday, December 7, 2026 at 11:30 AM PT (was November 23, 11:30 AM PT). Every variant, including `bankroll_20`, can keep placing new fake-money bets until then. After that the bots stop new bets and settle anything still open. The hourly backup cron and the self-restarting job chain use the same new end time. Results still live in `data/week1/` (that folder name is just the run label, not a calendar week).
- Why: the owner approved two more weeks so the fleets, including the $20-to-$1,000 bankroll bots, have a longer stretch of fake-money results.
- Unchanged: fake money only, no wallet, no real trades, $10 hard max per bet including the taker fee, existing state and ledgers, `bankroll_20` starting balance and $1,000 goal.

## 2026-11-22 (evening, PT) — end the week1 trial; start a fresh two-week run in data/week2 through Dec 7
- Change: the first trial (`data/week1`) is frozen as-is on the `data` branch — no reset, no delete, no overwrite. A new paper run starts in `data/week2` from zero for every variant, including a fresh `bankroll_20` at $20 fake money with a $1,000 goal, and auto_pick ranking that uses only week2 results. New bets in this run stop Monday, December 7, 2026 at 11:30 AM PT. The results tool defaults to week2; pass `--run week1` to read the first trial.
- Why: the owner asked to close the first trial and start a clean two-week test, while keeping the week1 ledgers for the final breakdown.
- Unchanged: fake money only, no wallet, no real trades, $10 hard max per bet including the taker fee, week1 files on the data branch.

# Cash-out variants and 15-minute variants (week 2)

Added **new** paper-only variants to the week-2 two-week test (ends Monday, Dec 7, 2026, 11:30 AM PT). Existing variants, their week-2 ledgers, and the frozen week-1 data are unchanged.

Fake money only. $10 max per bet including the fee. No real trades, no wallet key.

## Cash-out (early sell) variants

Until now every paper bet was held to the official settlement. These new variants use the same entry rules as a strong week-1 strategy, then may sell early.

**How a sale is simulated:** we sell the full position into the live best BID, only if that bid's size is at least our share count (we do not walk the book). The taker fee on the sale is `shares × 0.07 × p × (1 − p)` with p = the bid. Proceeds = shares × bid − fee. P&L is proceeds minus what we paid to get in. If the bid is too thin, we keep holding (and may settle officially later).

**Exit rules (plain English):**

- **Take profit:** sell if the bid reaches 95 cents, or if selling now would lock in at least **+20%** after the sell fee (**+10%** on the 80-cent favorite cash-out, because those bets win small).
- **Stop loss:** sell if the position is down about **45%** (sale proceeds are 55% or less of what we paid).
- **Lead flip, little time left:** sell if the coin's price is on the other side of the price-to-beat from our bet, we are already in the back half of the window, and there is about a minute or less left.
- **Hold at least 20 seconds** after entry, so we don't flip out on the same print we bought.
- **Last 8 seconds:** we leave those for the official result instead of a last-second sale.

Every exit is logged (time, bid, size, fee, proceeds, reason) in `data/week2/cash_out_exits.csv`, and the trade ledger marks the outcome as `sold_early` with the correct P&L.

## 15-minute variants

Polymarket 15-minute Up/Down markets (`{coin}-updown-15m-{unix}`) exist for BTC, ETH, SOL, and XRP. BTC and ETH books were comfortably liquid when checked (Nov 23, 2026, afternoon PT). SOL and XRP 15-minute books exist but were thinner at the touch (sometimes only a handful of shares). We still added 15-minute variants for all four so the test can measure them; thin books may mean fewer fills or skipped bets when the ask is too small.

Timing gates are scaled ×3 (a 60–120s 5-minute window becomes 180–360s on 15 minutes). The "skip the first minute" toggle skips the first **3 minutes** of a 15-minute window. Trend reads for 15-minute variants use the last 3 hours of 1-minute candles. These 15-minute copies hold to official settlement (they are not cash-out variants).

## auto_pick and bankroll_20

Unchanged in behavior. They still rank and follow only the original **5-minute, hold-to-settlement** strategies. Cash-out variants and 15-minute variants are in the test and show up in results, but they are **not** ranking candidates for auto_pick (and therefore not what bankroll_20 follows).

# Crowd and max-profit paper variants (week 2)

Added two **new** paper-only variants to the week-2 test (ends Monday, Dec 7, 2026, 11:30 AM PT). Existing variants, their week-2 ledgers, and the frozen week-1 data are unchanged.

Fake money only. No real trades, no wallet key.

These two are **not** ranking candidates for auto_pick (and therefore not what bankroll_20 follows). auto_pick still ranks only the original 5-minute hold-to-settlement strategies.

## `crowd` — follow the most popular bet

Bets with the crowd on the 5-minute Up/Down market, mid-window (about 60–180 seconds left), at a normal stake (about $3–5, 5-share minimum, usual $10 cap including the fee).

It uses only official public APIs (no website scraping, no login):

1. **Chat / comments** from Gamma `GET /comments?parent_entity_type=Event&parent_entity_id=…`. Comments in the current window are counted as leaning Up or Down with a simple keyword list (up/pump/moon/long/green/bull vs down/dump/short/red/rekt/bear, and similar). A comment that hits both sides is ignored. Chat only counts as a signal when there are at least three classified comments and about two-thirds lean one way.
2. **Trade-flow popularity** from Data API v2 `GET /v2/trades?condition=…` (public, no key). It sums **buy** notional on Up vs Down in the current window (sells are not treated as a vote for the other side). One side needs about 62% of that buy flow, with at least about $15 traded, to count as a signal.
3. **Order-book imbalance** (bid size on Up vs Down) as a check. If flow and the book strongly disagree, it sits out.

If chat and flow agree (or chat is silent and flow is clear), it buys that side, as long as the ask is in a sensible range (about 25–90¢). If the comment feed is empty or the comments call fails, it falls back to trade flow and records that. These short 5-minute and 15-minute markets often have **zero comments** (`commentCount` was 0 when checked on Nov 23, 2026, PT); the API itself is reachable without auth. Results and the bot log will show how often comments were actually present.

## `max_profit` — grow the fake bankroll as fast as possible, without going to zero

Its **own** fake-money account, starting at **$100**. It does not share the $20 bankroll_20 account.

It may use any signal from the other paper strategies in the same window (the strong week-1 names, their 15-minute copies, and crowd when that has a clear read), on **both the 5-minute and 15-minute** markets, either side. It can sell early with the same cash-out rules as the cash-out variants (take profit at 95¢ or about +20% after the sell fee; stop if down about 45%; exit if the lead flips against it late in the window).

**Sizing:** half-Kelly from its estimated chance of winning and the ask + fee, then capped so any **single** bet is at most **25%** of current equity, never more than cash on hand, and never so large that a loss would break the **$12 floor**. If cash falls below $12, it pauses until a settlement brings it back. It can have a 5-minute and a 15-minute bet open at the same time, but each is still capped at 25%.

**The $10 cap:** the usual $10-per-bet ceiling is a real-money safety rule. Because this is **fake money**, `max_profit` is allowed to exceed $10 on a single paper bet (still bounded by the 25% / floor rules above). **Do not use this variant with real money as-is.**

**Maker-style entries:** when the spread is at least 2¢ and there is time, it rests a paper limit at the best bid and only fills if the ask crosses that price (no taker fee on that fill). If it has not filled with about 40 seconds left, it takes the ask if the trade still fits the caps.

Bankroll history is written to `data/week2/max_profit_history.csv`. `pull_results.sh` / summarize prints the current max-profit balance.

# A/B hedge paper variants (week 2)

Added three **new** paper-only variants to the week-2 test (ends Monday, Dec 7, 2026, 11:30 AM PT): `ab_hedge_5m`, `ab_hedge_15m`, and `ab_hedge_1h`. Existing variants, their week-2 ledgers, and the frozen week-1 data are unchanged.

Fake money only. $10 max per bet including the fee. No real trades, no wallet key.

These three are **not** ranking candidates for auto_pick (and therefore not what bankroll_20 follows). auto_pick still ranks only the original 5-minute hold-to-settlement strategies.

## The idea

An A bot and a B bot play opposite sides, trying to pull a win off a loss. Buying both sides at the same moment always loses a little, because Up plus Down together cost a bit over $1 once you add the fee. So A bets first, and B only buys the other side later if that side gets cheap enough that the two together cost under $1 by a margin. Then one of them pays out $1 at settlement and the pair locks a small win. If the other side never gets cheap, A just rides to the official result alone.

Hourly markets have more time for the other side to get cheap, which is why we run the same idea on 5-minute, 15-minute, and 1-hour Up/Down markets. 1-hour slugs are `{coin}-updown-1h-{unix}` (verified on the public Gamma API on Nov 23, 2026, PT, for BTC, ETH, SOL, and XRP). Bitcoin's bot did not previously watch the 1-hour family; that slug is now in its timeframe list so the 1-hour hedge can run.

## How a pair is placed

- **Leg A:** early-ish in the window, on the side the coin's price already leads (spot vs the price to beat). About $5 including the fee, at least 5 shares, usual $10 cap. The lead has to be bigger than the usual price-to-beat noise, so A does not bet when the coin is basically flat. Asks outside about 20–80¢ are skipped. The best ask must be large enough to fill the whole order (we do not walk into worse prices). Thin books, especially on SOL and XRP, will often mean a skipped bet.
- **Leg B (lock_profit):** during the rest of the window (leaving the last seconds alone), watch the opposite side's best ask. Buy the **same number of shares as A** only if A's entry cost per share + B's ask + both taker fees (`shares × 0.07 × p × (1 − p)`) is at least **2 cents under $1/share**. That locks a guaranteed profit at settlement.
- **Leg B (limit_loss), optional:** if a cheap lock never appears, but we are in the back half of the window, A has been held for a short minimum time, the price lead has flipped against A, and A is down about 40% (or the other side is a heavy favorite), B may still buy if the locked loss is at most about **10 cents/share**. This is a damage cap, not a guaranteed win, and it is logged separately as `limit_loss`.
- **Otherwise** A is held to official settlement alone (`a_only`).

Each pair is written to `data/week2/ab_hedge_pairs.csv` (window, A side/price, B price or none, type, P&L) once both legs have settled (or A settles with no B). `pull_results.sh` / summarize prints a short pair breakdown alongside the usual per-variant ledgers (`trades_ab_hedge_5m.csv` and the 15m/1h twins).

## Other fix in this same change (Bitcoin bot errors)

On the evening of Nov 23, 2026, PT, the Bitcoin 5-minute family was logging the same error over and over: `KeyError: 'min_edge'` inside `strategy.decide`, called from the meta copier. Meta was allowed to consider the $20 bankroll account (and any other variant missing a `min_edge` setting) as a leader to copy. Because that account was doing well, meta crashed every cycle and skipped later 5-minute variants in the same pass (including crowd, max_profit, and bankroll_20).

The fix: `min_edge` is now read with a default of 0 so a missing setting cannot crash a cycle; meta no longer ranks or copies copiers, cash-out variants, or the excluded experimental ones (crowd, max_profit, ab_hedge, bankroll_20); and one variant throwing an error can no longer abort the rest of that timeframe's pass. No bots were cut.

The start-next-slice workflow now looks for `data/week2/FINISHED` (the current test) instead of `data/week1/FINISHED`.

# 2026-11-24 — A/B hedge v2 (fake money)

Overnight v1 results (as of Nov 24, 2026, 9:20 AM PT) showed the same pattern on all four fleets: lock_profit was consistently green, but every a_only ride was a full ~$5 loss, and `limit_loss` never fired. Combined, that left the book well in the red (about −$199 across BTC/ETH/SOL/XRP). This note adds `ab_hedge_v2_5m` / `_15m` / `_1h` beside the original variants so we can compare. v1 is unchanged — it was too strict, not a crash.

Fake money only. No live orders, no wallet key.

## Diagnosis: why `limit_loss` never triggered

Not a crash. Decision logs show `limit_too_wide` and `no_hedge` on the a_only paths (for example ETH: "A is badly losing, but hedging Down at 85–98c would lock a 60–72¢/share loss (cap is 10c)").

v1 only considers a damage-limit B buy in the **back half** of the window, after a minimum hold, when the lead has flipped **and** A's bid is down 40% or the other mid is ≥70¢, **and** the locked loss is ≤10¢/share. When A is actually losing, B is expensive, so the locked loss is far above 10¢/share and the hedge is skipped. The 10¢ cap and the "B is a heavy favorite" gate fight each other. On 71/71 a_only trade paths we could reconstruct from the public Data API, v1 would have fired `limit_loss` zero times and seen `limit_too_wide` on all of them.

All 72 a_only pairs lost in full (about −$5 each, −$359.78 total). Lock_profit on the other 454 pairs made about +$160. 5-minute was the worst; 1-hour was roughly breakeven to slightly green on ETH/XRP (no a_only there).

## What the backtest said

Using paginated public trades as a fillable-book proxy (best ask must be large enough for A's share count; no walking the book):

- After A filled, a fillable B ask **was** often available. The best fillable B on those a_only windows averaged about 42–45¢, and the best-possible cap averaged a −$1.17 locked loss (range about −$0.37 to −$4.94). If we had always taken that best cap, a_only would have been about −$88 and the combined book about **+$72**. So a hedge could have capped most of these, at a cost — just not inside v1's 10¢/share cap.
- 21 of 72 a_only windows had a fillable combined cost ≤ $1.03/share at some point (a near-lock). v1 waited for a 2¢ profit (combined ≤ $0.98) and often missed it; six windows even had a theoretical 2¢ lock that we did not take (fleeting or after we had already given up).
- Selling A into a ~40–45¢ bid, on its own, was worse than buying B (cash-out-only net about −$19 to −$61). Cash-out is the right fallback when B is thin, not the main cap.
- Simple cap rules, leaving v1's lock_profit rows as they actually settled:

  - First fillable B at ≥50¢: hits 71, average hit −$2.29, combined net about −$7.
  - First locked loss ≤ $1.50: hits 49, misses 22 still at −$5, average hit only −$0.58, combined net about **+$17**. Best of the tight caps, but it leaves the gapped books uncapped.
  - First locked loss ≤ $1.00: net still negative (~−$22).
  - Soft lock at combined ≤ $1.03 only: hits 21, not enough by itself.

- The rule that looked best on this sample was a **cascade**: take a 2¢ lock when it appears; otherwise a soft lock at combined ≤ $1.03; otherwise, once B has risen off its post-A low (or is already 50¢+, or the lead has flipped / A's bid is ≤40¢), buy B if the locked loss is ≤ $1.50, or ≤ $3.00 if the book has already gapped, or still buy B if that is meaningfully better than riding A's full ~$5. On the overnight a_only set that was 70/72 hits, a_only about −$122, **combined net about +$38** (BTC ~+$26, ETH ~+$18, SOL ~−$7, XRP ~−$4) if lock_profit is left unchanged. Two windows had no usable B and would still be a_only (cash-out is meant to catch those live).
- Tightening A's max ask alone (skip 70–80¢ entries) also helps the net, but 80–90¢ actually locked most of the time and was profitable. The leak is the uncapped a_only, not expensive A by itself. v2 keeps the same A window and 80¢ max ask.
- Risk we could not fully measure: a soft lock at $1.03, or an early $1.50 cap, might fire on a window that would have locked a 2¢ profit a few seconds later. A 2¢ lock is still preferred when it is on the book. The cap only fires after a short hold and only when the other side has moved against us, so a steadily cheapening B should still be left alone until it locks.

Public trade prints are a proxy, not our live best-ask/size snapshots. Thin SOL/XRP 5-minute books were the noisiest (some first fillable B prints at 80–90¢).

## Rule changes in v2

v1 (`ab_hedge_5m` / `_15m` / `_1h`) is untouched.

v2 keeps the same A entry (leading side, about $5 including the fee, same time windows, 20–80¢ ask band, same share count for B, best-ask must fill, still excluded from auto_pick / bankroll_20). New B / exit rules:

1. **lock_profit** — still at least 2¢/share of guaranteed profit (combined cost ≤ about 98¢). Taken immediately when it is on the book.
2. **soft_lock** — if the combined taker cost is ≤ $1.03/share, buy B anyway and accept a scratch or a few cents of locked loss. This is the "Watching Up at 26¢: combined 103.7¢… too soon to cap" case from v1.
3. **limit_loss** — no back-half requirement. After a short hold (10s on 5m, 20s on 15m, 60s on 1h), buy B when any of these is true: the lead has flipped, A's bid is ≤40¢, B's ask has risen at least 5¢ off the best print we have seen this window and is at least 40¢, or B is already 50¢+. Cap the pair at about −$1.50 when we can, or −$3.00 if the book has gapped, or still buy B if that is at least 25¢ better than riding A to a full loss. Combined cost may be over $1.
4. **cash_out** — if we need to cap and B is too thin or even a wide cap would be worse than selling A, sell A into the live best bid (when that bid can fill the whole size and the sale is better than a full loss). Used as a fallback, not the main hedge. These are not generic cash-out variants; auto_pick still ignores them.

Pairs still go to `data/week2/ab_hedge_pairs.csv`, with `soft_lock` and `cash_out` as statuses alongside `lock_profit` / `limit_loss` / `a_only`. `summarize.py` now breaks the recap out by variant so v1 and v2 sit side by side.

## Deploy

Safe deploy: push `main`, wait for a fresh state save to the `data` branch, then cancel the in-progress slice so the `if: always()` chain starts a new slice on the new SHA.

- BTC: (fill after deploy)
- ETH: (fill after deploy)
- SOL: (fill after deploy)
- XRP: (fill after deploy)

Early live v2 pairs will be added here once the new slices have settled a few windows. Until then, v1 is still running in parallel for a clean comparison. This is still week-2 paper, through Dec 7, 2026, 11:30 AM PT. Week-1 data was not touched.

# 2026-11-24 — price_lag, sum_arb, and a daily-loss kill switch (fake money)

New paper variants, run beside the existing ones, on 5-minute, 15-minute, and hourly Up/Down markets for all four fleets. They are excluded from auto_pick and bankroll_20. Per-bet cap remains $10 including the fee. Fake money only; no live orders, no wallet key.

## What was built

### 1. `price_lag_5m` / `_15m` / `_1h`

The idea is a real lag edge: live exchange spot jumps, and the Polymarket book has not caught up yet.

**How these markets resolve.** Polymarket's crypto Up/Down markets resolve on Chainlink's 60-second TWAP (for BTC, the `btc-usd-twap-60s-streams` feed; the same rule applies to ETH, SOL, and XRP). "Up" if TWAP60 at the window end is at least TWAP60 at the window start. Official Chainlink Data Streams REST/WebSocket access needs an API key we do not have, and Polymarket's `price.crypto.twap` channel also needs CLOB credentials, so we do not call those. What we *can* use:

- **Strike (price to beat):** official `eventMetadata.priceToBeat` once Polymarket publishes it; otherwise the *previous* window's official `finalPrice` (that value is this window's strike, once it appears, usually a short time after the close). Until then, the bot's existing proxy: our own last-60-second spot TWAP, or a Coinbase 1-minute typical price. The usual basis-noise term stays in the probability model (Coinbase-vs-Chainlink, about $15 sd on BTC, 3–4 bps on the alts).
- **Live spot:** the same public USD feeds the bot already polls every cycle — Coinbase Exchange, Coinbase retail, Kraken, Bitstamp — now with per-feed wall-clock latency recorded. Gemini is pinged as an extra USD print and used only when it is within 20 bps of the others. Binance.com returned HTTP 451 (geo-blocked) from this environment; Binance.US was reachable but printed a stale/off price; Bybit returned 403; OKX is a USDT book and is not mixed into a USD strike.

**When it bets.** It estimates P(Up) with the existing normal-CDF / remaining-time / short-term-vol model. It bets only when the best ask on a side is below that model probability by at least 5¢ after the taker fee (`shares × 0.07 × p × (1−p)`), **and** spot has jumped by a fresh threshold in the last 8 seconds (BTC $20, ETH $1.50, SOL $0.12, XRP $0.0015 — about 1.5× the usual proxy noise). A fat model-vs-book gap with no fresh move is logged as a stale edge, not a trade. About $5 including the fee, 5-share minimum, $10 cap. Best ask must fill the whole size.

These variants are allowed in the first minute of a 5-minute window (and the first three minutes of a 15-minute window), because a lag edge is most useful before the book catches up. The global first-minute skip is unchanged for every other bot.

Every qualifying edge (fresh or stale) is written to `data/week2/price_lag_trades.csv` with model probability, ask, edge, strike source, size of the spot jump, and feed latency.

### 2. `sum_arb_5m` / `_15m` / `_1h`

Every poll, if best ask Up + best ask Down + both taker fees is at least 2¢ under $1/share and both best asks can fill, buy the same number of shares of each side (total under $10). That locks a guaranteed profit at settlement. Every combined-cost-under-$1 print is logged to `data/week2/sum_arb_ops.csv` even when the book is too thin or the edge is inside the 2¢ buffer. This is likely rare; the log is the point.

### 3. Daily-loss kill switch (new variants only)

Each of the new variants pauses itself for the rest of the PT calendar day if its own settled paper P&L for that day is at or past −$20 (two full $10 losses, or four typical $5 ones). Existing variants are not touched. Week-2 data so far (BTC snapshot around midday PT on Nov 24) showed `blend_wide`, `model_early`, `legacy_fixed`, `crowd`, and `main` slightly green and several others red, including `ride_favorite` and early `ab_hedge`; nothing existing was disabled in this change.

`summarize.py` (and therefore `pull_results.sh`) now prints a price-lag line and a sum-arb line: how often edges appeared, how many were fresh vs stale or too thin, and settled paper P&L.

## Deploy

Safe deploy: push `main`, wait for a fresh state save to the `data` branch, then cancel the in-progress slice so the chain restarts on the new SHA.

- BTC: (fill after deploy)
- ETH: (fill after deploy)
- SOL: (fill after deploy)
- XRP: (fill after deploy)

Early opportunity counts, feed latency, and paper P&L will be added here once the new slices have had a first stretch. This is still week-2 paper, through Dec 7, 2026, 11:30 AM PT. Week-1 data was not touched.

# 2026-11-24 — price_lag fresh-jump fix (alts) and ab_hedge_5m cut (fake money)

Paper trading only. No real orders, no wallet key. Week-1 data untouched; week-2 keeps running through Dec 7, 2026, 11:30 AM PT.

## 1. price_lag: smaller fresh-jump bar ($0.0015 -> $0.0003)

**What:** `price_lag_5m`, `price_lag_15m`, and `price_lag_1h` now need a $0.0003 spot jump in the last 8 seconds (`min_fresh_usd`), down from $0.0015. Nothing else in price_lag changed: still a 5¢ edge after the fee, about $5 a bet, $10 cap, daily −$20 kill switch, and the jump must be in the bet's direction.

**Why:** the old bar was badly set. BTC's $20 is about 0.034% of spot; the XRP bar was about 0.16–0.17% of spot. Across all four alt fleets (about 600–700 logged edges each; 699 here) the biggest fresh move ever seen was about 0.089% of spot, so **zero** edges ever counted as fresh and these variants never traded. The new bar is the same %-of-spot as BTC's $20, and is also the level that gives about the same hit rate BTC has (about 5% of logged edges fresh).

## 2. ab_hedge_5m (the original v1) switched off

**What:** `ab_hedge_5m` now has `"enabled": false` in `variants.json` — the same switch already used for `contrarian`, `breakout_scale`, etc. The bot stops opening new ones; any bet already open still settles normally; its history stays in `summarize.py` / `pull_results.sh`.

**Why:** 257 settled bets in this fleet, net **−$46.99** fake. It lost in every fleet: BTC 244 bets −$56.13, SOL 211 −$69.12, ETH 263 −$47.98, XRP 257 −$46.99. The cheap-hedge "lock profit" wins are small, and the few times A rides alone and loses wipe them out.

Still running: `ab_hedge_15m`, `ab_hedge_1h` (v1) and all `ab_hedge_v2_*`. auto_pick / bankroll_20 ranking (originals only) and the $10 per-bet cap are unchanged.

This deploy also picks up the price_lag direction-rule commit that was already on `main` but not in the slice running since 2:05 PM PT.

## Deploy

Checks before push: `python -m py_compile *.py`, a dry `load_variants()` (ab_hedge_5m dropped, other ab_hedge variants kept), and `summarize.py --run week2` on the latest data branch (ab_hedge_5m history still shown).

Same safe method as before: push `main`, wait for the running slice's next state save to `data`, cancel that slice so the chain restarts on the new commit, confirm a fresh heartbeat.

(Run IDs and restart times are added right after the restart.)

# 2026-11-24 (8:50 PM PT) — cut ab_hedge_v2_5m and ab_hedge_15m (v1) (fake money)

Routine tune-up. Both variants have lost money in all four fleets over a meaningful sample, so they are disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 8:45 PM PT:
- ab_hedge_v2_5m: BTC 116 settled -$20.29, SOL 110 -$16.52, ETH 108 -$13.45, XRP 102 -$23.75. Total 436 settled, -$74.01. Win rate sits at ~50% because A and B are opposite sides, so fees and the soft-lock/limit-loss cost decide the result, and that cost has been negative everywhere.
- ab_hedge_15m (v1): BTC 161 settled -$4.97, SOL 156 -$43.53, ETH 156 -$28.74, XRP 151 -$27.05. Total 624 settled, -$104.29.

Kept running for more data: ab_hedge_v2_15m (also negative so far, ~320 settled, about -$69, to be reviewed next), ab_hedge_1h and ab_hedge_v2_1h (small samples, about breakeven / slightly negative). price_lag changes from 5:06 PM are still too new to judge. auto_pick / bankroll_20 unchanged (originals only). $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-25 (12:55 AM PT) — cut ab_hedge_v2_15m (fake money)

Routine tune-up. ab_hedge_v2_15m has lost money in all four fleets over a meaningful sample, so it is disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 12:50 AM PT (settled A/B pairs):
- BTC 57 pairs -$19.30, SOL 58 -$30.69, ETH 57 -$26.63, XRP 53 -$25.62. Total 225 pairs, -$102.24.
- Only 5 of 225 pairs locked a profit; most ended as small soft-lock losses and the limit-loss caps did the real damage.

Still running: ab_hedge_1h and ab_hedge_v2_1h (only ~14 settled pairs each per fleet, slightly negative; review when the sample is bigger). price_lag variants are mixed by fleet and still small. auto_pick / bankroll_20 unchanged (originals only). $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-25 (4:55 AM PT) — cut ab_hedge_v2_1h and the favorite cash-out copy (fake money)

Routine tune-up. Two variants disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 4:50 AM PT:
- ab_hedge_v2_1h (settled A/B pairs): BTC 18 -$6.79, SOL 18 -$10.04, ETH 18 -$7.03, XRP 18 -$11.48. Total 72 pairs, -$35.34; only 3 of 72 locked a profit. Same failure pattern as the already-cut v2 5m/15m.
- Favorite cash-out copy (ride_favorite_xo on BTC, ride_favorite_80_xo elsewhere): BTC 181 -$61.96, SOL 222 -$45.03, ETH 218 -$61.10, XRP 203 -$142.33. Total 824 bets, -$310.42. The hold-to-settlement originals lost less in every fleet (-$15.69 / -$19.42 / -$1.36 / -$116.36), so selling early is making it worse.

Still running: ab_hedge_1h v1 (about 30 pairs per fleet, mixed: -$3.51 / -$13.25 / -$3.45 / +$2.55). price_lag_1h is 0-for-12 outside BTC but only 17 settled total; watching it. Other _xo variants unchanged. auto_pick / bankroll_20 unchanged (originals only). max_profit sources unchanged (none were cash-out copies). $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-25 (9:00 AM PT) — cut price_lag_1h (fake money)

Routine tune-up. One variant disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 8:55 AM PT (settled bets):
- price_lag_1h: BTC 9 settled -$11.76, SOL 6 +$2.22, ETH 7 -$14.37, XRP 7 -$22.78. Total 29 settled, 10 won, -$46.69 (losing in 3 of 4 fleets). It was flagged "watching" at the 4:55 AM tune-up; it kept losing.

Still running: price_lag_5m and price_lag_15m (mixed to positive; price_lag_15m is up in all four fleets). ab_hedge_1h v1 unchanged. auto_pick / bankroll_20 unchanged (originals only). $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-25 (4:50 PM PT) — cut crowd (fake money)

Routine tune-up. One variant disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 4:45 PM PT (settled bets):
- crowd: BTC 127 settled -$5.07, SOL 192 -$71.36, ETH 103 -$51.63, XRP 90 -$23.29. Total 512 settled, 300 won, -$151.35 — losing in all four fleets. (Here: 90 settled, -$23.29.) Bitcoin, its one-time bright spot, went 0-for-6 (-$24.71) in the last 6 hours.

max_profit still lists crowd as a signal source and still reads crowd's signal directly (it doesn't check "enabled"), so max_profit's behavior is unchanged. auto_pick / bankroll_20 unchanged (originals only). $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-25 (8:50 PM PT) — cut price_lag_5m (fake money)

Routine tune-up. One variant disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 8:45 PM PT (settled bets):
- price_lag_5m: BTC 27 settled -$43.44, SOL 63 -$32.06, ETH 129 -$10.76, XRP 25 +$14.34. Total 244 settled, -$71.92 — losing in 3 of 4 fleets. (Here: 25 settled, +$14.34.) ETH alone lost -$18.70 on 22 bets in the last 6 hours.
- The slower price_lag_15m stays on (up in 3 of 4 fleets: ETH +$51.47, XRP +$18.71, SOL +$4.39, BTC -$11.24).

auto_pick / bankroll_20 unchanged (originals only; price_lag was never in their pool). $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-26 (12:50 AM PT) — cut ride-the-favorite (fake money)

Routine tune-up. One variant disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 12:45 AM PT (settled bets):
- Ride the favorite (ride_favorite on BTC, ride_favorite_80 elsewhere): BTC 285 settled -$9.78, SOL 310 -$28.40, ETH 401 -$20.88, XRP 245 -$122.77. Total 1,241 settled, -$181.83 — losing in all four fleets even though it wins 80-87% of bets (the 80c+ prices plus fees eat the wins). (Here: 245 settled, -$122.77.) Last 6 hours: ETH 27 settled -$10.90, BTC 9 -$2.93, SOL 6 -$0.48.

max_profit reads its source signals straight from the variant list (it doesn't check "enabled"), so max_profit's behavior is unchanged. auto_pick / bankroll_20 still rank only the original 5-minute hold-to-settlement strategies; the cut ones simply drop out of that pool. $10 per-bet cap unchanged.

Deploy: push main, wait for the running slice's next state save, cancel it so the chain restarts on the new commit. Paper mode only; data/week1 untouched.

# 2026-11-26 (4:55 AM PT) — routine cuts (fake money)

Routine tune-up. Variants disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 4:55 AM PT (settled bets):
- down_ride: SOL 109 settled -$34.28, ETH 100 -$57.57, XRP 92 -$10.90 = 301 settled, -$102.75, losing in every fleet that runs it.
- trend_volume_xo (XRP): 76 settled, 50% win, -$25.95 (0 for 3 in the last 6 hours).

max_profit reads its signals from the variant list regardless of "enabled", so it is unchanged. auto_pick / bankroll_20 still rank only the original 5-minute hold-to-settlement strategies; cut ones drop out of that pool. $10 per-bet cap unchanged. Paper mode only; data/week1 untouched.

# 2026-11-26 (8:55 AM PT) — cut ab_hedge_1h (fake money)

Routine tune-up. One variant disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 8:50 AM PT (settled pairs): ab_hedge_1h is the last A/B hedge still on, and it is losing in all four fleets — BTC 107 -$0.45, SOL 108 -$22.07, ETH 109 -$12.84, XRP 105 -$1.05; 429 settled, -$36.41 combined (about -2% of money bet, i.e. it doesn't beat fees). The 5m/15m and v2 hedges were already cut for the same reason.

auto_pick / bankroll_20 unchanged (ab_hedge was never in their ranking). $10 per-bet cap unchanged. Paper mode only; data/week1 untouched.

# 2026-11-26 (4:55 PM PT) — cut trend_volume (fake money)

Routine tune-up. Variants disabled (no new bets; open bets still settle; history kept in data/week2). Nothing else changed.

Run-to-date week-2 numbers at 4:55 PM PT (settled bets):
- trend_volume (XRP): 101 settled, 50% win, -$17.31.
- trend_volume across fleets: BTC 73 settled -$25.15 (already cut), ETH 69 -$15.67, XRP 101 -$17.31, SOL 89 -$3.68 (kept for now, near flat). Win rate ~50% at the prices it buys isn't enough to cover fees.

max_profit reads its signals from the variant list regardless of "enabled", so it is unchanged. auto_pick / bankroll_20 still rank only the original 5-minute hold-to-settlement strategies; cut ones drop out of that pool. $10 per-bet cap unchanged. Paper mode only; data/week1 untouched.

# 2026-11-26 (8:15 PM PT) — real-money scorecard (reporting only; fake money)

Reporting change only. No trading behavior changed, and the GitHub Actions bot does not import or run `summarize.py`, so the running slice was not restarted.

`summarize.py` now grades the week-2 finalists against a fixed pass/fail bar that was set before the two-week test ends. The finalist list lives in `scorecard.json` so it can change without a code edit.

Bar (all four must pass): at least 300 settled bets; net fake P&L above $0 after fees; no Pacific Time calendar day worse than -$20; net P&L above $0 on bets settled on or after Nov 30, 2026 PT. Daily and second-half figures use settlement time in Pacific Time.

Verdicts: PASS, FAIL, or NOT YET (only the bet count is still short, and/or the second half has not started, and nothing else has failed). Nothing is a green light for real money until the verdict is PASS.

Commands (from a checkout that also has the `data` branch's `data/week2` folder):

    python3 summarize.py --scorecard --run week2
    python3 summarize.py --run week2          # usual recap, now with the scorecard at the end

`pull_results.sh --scorecard` also works, because that script forwards extra args to `summarize.py`. Paper mode only; data/week1 untouched.

# 2026-12-01 — two new paper variants: late_lead and maker_control (fake money only)

Asked for on Dec 1 ("start them now"). Turned ON immediately. Both use the REAL current taker
fee: `fee_rate` in variants.json (late_lead 0.01 = Polymarket's rate on this coin's crypto
markets since 2026-11-20 23:59 UTC; maker_control 0.0 because makers pay no fee). Every other
variant, including the frozen finalists, still uses config.TAKER_FEE_RATE = 0.07 and behaves
exactly as before (checked: ~46,000-56,000 random decisions per fleet, identical before/after).
Both are `exclude_from_rank`, so auto_pick / bankroll_20 never follow them.

- `late_lead` (5m): the control model, but only 30-90 s before the window ends, only when the coin
  is already at least `min_lead_pct` (same as model_lead) past the price to beat in the model's
  direction, and only when the ask leaves at least 3c of edge after the real fee. $1 + $1 per
  extra 1c, cap $5 incl. fee, rounds up to the 5-share minimum (max $5). Holds to settlement.
- `maker_control` (5m): the control model, but a paper resting BUY limit at fair value minus 3c
  (rounded down, always 1c+ under the best ask), placed with 60-240 s left (up to 3 per window).
  Honest fills (maker.py): only public taker SELL prints of that outcome strictly BELOW our price,
  after placement (+1 s) and before our cancel, adding up to our full size; prints at our price
  and opposite-outcome fills don't count; prints just before a cancel still fill us. Cancels when
  the model puts fair value below our price, flips side, or at 30 s left. $0 fee, no rebate.

Code: strategy.fee_per_share() takes an optional per-variant rate (default unchanged);
new maker.py; bot.py calls maker.decide() for mode "maker" and maker.check_fills() each cycle.
summarize.py leaves these two out of the "real fee" re-pricing (they already pay the real rate).

# 2026-12-01 — real-fee reporting (reporting only; fake money)

Polymarket cut the crypto taker-fee rate at 2026-11-20 23:59 UTC: 0.01 on all crypto except
BTC 5m/15m Up/Down (0.05). Checked live on Dec 1 via `clob.polymarket.com/clob-markets/<id>`
(`fd.r` = 0.01 for SOL/ETH/XRP 5m). The bots still charge themselves the old 0.07.

`summarize.py` now shows a "real fee (estimate)" P&L next to the official one:
- normal recap: per-variant line, a `real fee*` column in the comparison table, the all-variants
  total and today's all-variants total;
- `--scorecard`: a second, info-only table with the same bar at the real fee and its own verdict.
  The official verdict is unchanged.

Real fee = shares x rate x p x (1-p) (computed by scaling the recorded 0.07 fee, incl. the cash-out
sell fee) on fills after the switch; earlier fills unchanged. Rows that record their own `fee_rate`
(variants that already charge the real rate) are left as they are. ESTIMATE: it does not count extra
bets a lower fee would have allowed.

summarize.py is not imported by the running bot: no restart, no change to variants.json,
scorecard.json, or bot code.
