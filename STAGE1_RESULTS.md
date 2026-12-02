# Stage 1 results: does the Zollman effect replicate?

Figure: `results/stage1_zollman.png`. Data: `results/stage1_*.csv`. Runs: 2,000 per cell (bandit), 1,000 per cell (Battleship).

## Two-armed bandit
- **Yes, clearly.** With 10 trials a round, the cycle ends with everyone on the better arm far more often than the
  complete graph across a wide band of gaps: at ε = 0.01, 0.55 vs 0.29; at ε = 0.025, 0.92 vs 0.59; at ε = 0.05, 0.99 vs 0.84.
- The effect disappears when the problem is easy (ε = 0.1 with n ≥ 10, or ε = 0.05 with n = 50).
- At the hardest settings (ε = 0.001) few runs finish within 1,000 rounds on any graph, and the sparse graphs look
  worse only because they are slower. A longer horizon is needed there.
- With these parameters the effect covers more of the range than Rosenstock et al. (2017) report. Their parameter
  ranges differ (they vary group size and trials more widely), so this needs a matched comparison before anything
  is claimed.

## Battleship, free data sharing (honest Decoys)
- **There is a density penalty, but it lives at the dense end.** Only the complete graph locks in on a Decoy often:
  20% of runs at ε = 0.05, n = 5; 17% at n = 10; 6% at ε = 0.1, n = 5. Every other graph stays at 4% or below.
- **Lock-in is permanent; slowness is not.** At 60 rounds the cycle looks worst in the hardest cell (40% correct), but
  it has no lock-in at all; by 120 rounds it reaches 79%, while the complete graph stays at 80% with 20% stuck on a Decoy.
- So performance is an inverted U in density: mean degree 4 to 8 does best.
- Mimic Decoys look much like honest ones at the complete graph and slow sparse graphs down a little.
- Easy problems (ε = 0.2) show no penalty at all.

## What this means for the design
1. **H1's data-sharing half passes the Phase 0 gate**, in both environments.
2. **Calibration candidates for the three difficulty levels:** hard ε = 0.05 (n = 5 or 10), medium ε = 0.1 (n = 5),
   easy ε = 0.2. To be confirmed once claim sharing is in.
3. **Sixty rounds mixes up slowness with error** on sparse graphs in the hard cell. Report Decoy lock-in alongside
   correct consensus, and consider 120 rounds for the hard level (already in the parameter maps).
4. **The penalty is concentrated at the complete graph,** which makes the dense end of the density curve the place
   where standing and the settling norm have the most to show.

## Next (stage 2)
Claim sharing (leads and coarse confidence, weighted by κ), bounded attention, the isolated-ensemble references
(share correct, majority vote, pass@n), and the cascade check for H1's claim-sharing half.
