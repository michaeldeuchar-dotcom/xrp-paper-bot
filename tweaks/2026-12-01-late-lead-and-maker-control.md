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
