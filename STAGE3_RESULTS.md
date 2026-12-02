# Stage 3 results: hearings and Mutual Responsiveness

Figure: `results/stage3_hearings.png`. Data: `results/stage3_*.csv`. Calibration: `results/stage3_calibration.csv`.
500 runs per cell (standard error about 0.02 on a share near 0.8); random graphs averaged over 5 draws. These are
**calibration runs with untuned rivals**, not confirmatory tests. The individualist and institutional rivals (H3, H5)
are not built yet.

## Modelling decisions (Dan, 2 December 2026)
1. **After a hearing, the agent's own check replaces the claim.** If the agent's own data concur (they now favour the
   claimed sector), the claim keeps a verified bonus of ω = 0.5 of its normal weight.
2. **Claims accumulate with decay.** Calibrated: decay δ = 0.9 per round, weight κ = 2. Under pooling this gives Decoy
   lock-in of 0% on the cycle, 10% on random-8 and 16–20% on the complete graph (medium and hard levels).
3. **Hearings alternate with tests of the agent's own lead** (at most one hearing round in two).
Also: defeat is judged on own data; Mutual Responsiveness moves only hearing sweeps; γ = 0.1, q = 2; bounded attention b = 1.

## Results by hypothesis (equal reliability unless noted; team answer correct, Decoy lock-in in brackets)

### H2, scope: the pattern holds
| | pooled, complete | standing, complete |
|---|---|---|
| claims, medium | 0.73 (0.16) | **1.00 (0.00)** |
| claims, hard | 0.75 (0.20) | **0.97 (0.00)** |
| bounded attention, medium | 0.81 (0.14) | **1.00 (0.00)** |
| bounded attention, hard | 0.85 (0.10) | **0.99 (0.00)** |
| free data, medium (control) | 0.93 (0.06) | 0.94 (0.06) |
| free data, hard (control) | 0.81 (0.18) | 0.86 (0.14) |

- Under both bottlenecks, standing removes lock-in on every graph, and the gain grows with density.
- Under free data sharing it is close to idle at the medium level. At the hard level it gains 5 points on the complete
  graph, which may fail H2's equivalence test, depending on the margin; it should be compared with matched random
  exploration (stage 5).
- Standing costs a little on sparse graphs at the hard level (cycle 0.95 vs pooled 0.98): hearings spend sweeps.
- On the ladder: under claim sharing, pooled teams on the complete graph fall below the isolated vote at the medium level
  (0.73 vs 0.93); standing teams beat it everywhere.

### H4, against reliabilism: the pattern holds, with a volume caveat
Complete graph, claims, medium: standing 1.00, random hearing 0.85, earned hearing 0.72, reputation 0.73, pooled 0.73.
- Earned hearing does **worse** than random hearing, not just no better. Likely mechanism: a partner's record is how often
  its claims match one's own lead, so earned hearing goes to partners who already agree, and in a cascade the majority
  rarely hears the minority.
- Reputation weighting never beats pooling, even with mixed reliability (its best case): 0.70 vs 0.65 on the complete
  graph at the medium level, and lower than pooling on the sparse graphs.
- **Caveat: hearing volumes are not matched.** Hearing sweeps per agent-round on the complete graph: standing 0.127, random
  0.091, earned 0.048. The design's random control should match earned hearing's volume, and a second control should match
  standing's. Until then, part of standing's edge over random hearing could be volume. **To do before stage 5.**

### H6, both conditions: fails as operationalized
- Mutual Responsiveness adds nothing: standing + MR ≈ standing everywhere (1.00 vs 1.00 medium; 0.96–0.97 vs 0.97 hard),
  and MR alone (pooled + MR) is at or below pooling, since it only pays γ.
- Why: in this model a hearing is personal (each agent must check a claim itself), so one partner's hearing doesn't spare
  another's, and with hearings alternating with own-lead tests there is no hearing overload for MR to relieve. MR has
  nothing to coordinate.
- This is the design's "one condition carries the whole effect" outcome. Before concluding that, the model should give
  MR a real job, for example under free data sharing, where dividing the sectors among partners does pay, or by letting a
  partner's completed hearing inform the others. That is a design question (see below).

### Other observations
- **Transient diversity:** under standing on the complete graph, only 83% of individual agents lead the Prize at the end,
  yet the team answer is right in 100% of runs. Standing keeps agents from converging while the plurality is right.
- **Early defeat is heavy under standing** (about 0.5 per agent-round on the complete graph): most claims about Water are
  dismissed on decisive own evidence before any hearing, as the account allows.

## Open questions for the design
1. **Matched-volume controls for H4:** random hearing at earned hearing's volume, and at standing's volume.
2. **Giving Mutual Responsiveness a job:** should a partner's completed hearing be visible to others (so MR can spare
   redundant checks), and should MR divide sectors under free data sharing? As built, H6 cannot pass.
3. **H3 is now decisive:** with the agent's own check replacing claims, standing resembles an individualist who explores
   partners' leads. Stage 5's rivals (Thompson sampling, the sophisticated updater, matched random exploration) will
   show whether checking adds anything over better individual inference.
