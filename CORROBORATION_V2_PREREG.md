# Corroboration test, version 2: fixed before running (2 December 2026)

**Why a second version.** Version 1 (CORROBORATION_RESULTS.md) failed: the idealized updater tied or beat standing. Its
escape route was end-of-inquiry aggregation, since the team's final plurality vote did the corroborating. Version 2 removes
that route. It is designed after the failure, is reported as exploratory, and is reported alongside version 1 whatever happens.

**Design.**
- Claim sharing, medium gap, κ = 2, decay 0.9.
- **Mimic Decoys made bursty** (mimic_conc = 1): a Decoy can give one agent a run of contacts that looks like the Prize. Telling
  such a run apart from the Prize needs independent agreement across agents.
- **Thin evidence**, four conditions: 20 rounds × 1 ping; 20 rounds × 2 pings; 60 rounds × 1 ping; 20 rounds × 1 ping with 30
  agents.
- **Primary outcome: member accuracy**, the share of agents whose own final lead is the Prize. No team vote: each member acts on
  their own belief.
- **Protocols:** pooled, standing, shared inquiry, idealized updater, realistic updater.
- **Tuning:** every protocol is retuned per condition on member accuracy (same grids as version 1), on calibration seeds, then
  run on fresh seeds.
- **Graphs:** random-8 (5 draws) and the complete graph, averaged.

**Prediction.** Standing or shared inquiry (whichever is better) beats the idealized updater on member accuracy by at least 3
points in at least 3 of the 4 conditions.
- If it does: the prediction holds.
- If the gap is within 3 points either way in most conditions: a tie.
- Otherwise: the prediction fails.

**Stopping rule.** No version 3. Team accuracy is reported as a secondary outcome.
