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
