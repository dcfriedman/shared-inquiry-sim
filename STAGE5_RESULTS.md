# Stage 5 results: shared inquiry against individualist and institutional rivals (H3, H5)

Data: `results/stage5_tuning_*.json` (tuning), `results/stage5_base_*.csv`, `results/stage5_stress_*.csv`.
Procedure: every protocol's free parameters tuned on calibration seeds (900+) by the same grid search, to maximize mean
team-answer accuracy over random-4, random-8 and the complete graph; then run on fresh seeds (2000+), 500 runs per cell.
Still Phase 0 (not preregistered), but with tuning parity and fresh seeds.

Rivals: Thompson sampling and ε-greedy explorers; a **sophisticated updater** that treats agreeing claims as possible echoes
and counts a sector claimed by several partners once, at the highest confidence; the credit incentive (Kitcher–Strevens);
a central scheduler that sees every lead and assigns sweeps; assigned review (a new claim circulates only after a random
referee checks it); and the full institution (scheduler + review).

## Complete graph, team answer correct (Decoy lock-in), regret per agent-round
| | claims, medium | claims, hard | bounded, medium | free data, hard |
|---|---|---|---|---|
| pooled | 0.72 (0.18) .059 | 0.73 (0.19) .043 | 0.81 (0.13) .040 | 0.83 (0.17) .016 |
| **standing** | **1.00** (0.00) .093 | **0.97** (0.00) .061 | **1.00** (0.00) .047 | 0.86 (0.14) .017 |
| **shared inquiry (standing + MR)** | **0.99** (0.00) .090 | 0.93 (0.00) .062 | **1.00** (0.00) .036 | **1.00** (0.00) .022 |
| Thompson sampling | 0.49 (0.50) .113 | 0.42 (0.56) .065 | 0.75 (0.22) .070 | **1.00** (0.00) .020 |
| ε-greedy | 0.73 (0.22) .087 | 0.73 (0.21) .058 | 0.90 (0.08) .069 | 0.98 (0.02) .072 |
| **sophisticated updater** | **1.00** (0.00) **.055** | **0.99** (0.00) **.046** | **1.00** (0.00) .038 | 0.83 (0.17) .016 |
| credit incentive | 0.43 (0.49) .123 | (see csv) | (see csv) | 0.94 (0.05) .038 |
| central scheduler | 0.65 (0.33) .165 | 0.58 (0.35) .157 | 0.78 (0.19) .137 | 0.98 (0.02) .092 |
| assigned review | 0.64 (0.26) .073 | 0.64 (0.24) .045 | 0.90 (0.07) .044 | (see csv) |
| full institution | 0.72 (0.15) .096 | 0.67 (0.21) .100 | 0.83 (0.12) .061 | 0.98 (0.02) .144 |

Stress tests (claims; random-8 and complete; κ = 4, mixed reliability, mimic Decoys): the same ordering. The sophisticated
updater matches or beats standing on the team answer in every condition (e.g. κ = 4, complete, medium: 1.00 vs standing
0.91, shared inquiry 0.98) and always has lower regret.

## What it shows
1. **H5, against institutionalism: shared inquiry wins.** Under both bottlenecks it beats the credit incentive, the scheduler,
   assigned review and the full institution by wide margins on dense graphs. Under free data sharing it matches the
   institutions on accuracy with a fraction of their regret (0.022 vs 0.092–0.144 on the complete graph, hard level).
   Tuned institutions mostly amplify cascades: the scheduler allocates sweeps by the tally of claims, so it follows the herd.
2. **H3, against individualism: split.** Shared inquiry beats the individual explorers (Thompson sampling, ε-greedy) under the
   bottlenecks by wide margins. But **the sophisticated updater matches or beats standing everywhere**, with lower regret, and
   under free data Thompson sampling matches shared inquiry. On the design's criterion ("fails if either does as well"),
   **H3 fails**, because of the sophisticated updater.
3. **On regret, the design's primary outcome for H1–H6, standing does worse than pooling.** Its hearing sweeps cost it
   (complete, claims, medium: 0.093 vs pooled 0.059), even though it ends with the right answer far more often. If regret
   stays primary, H2 fails too. The team's answer and correct consensus favor standing; regret over 60 rounds penalizes
   checking. Which outcome is primary was fixed in the design before these results; changing it now would need to be
   argued on independent grounds and reported as a change.

## Why the sophisticated updater does so well, and where it might not
In this model the cascade problem is a **double-counting problem**: echoed claims count as independent evidence. Standing solves
it by checking; the sophisticated updater solves it by not double counting. The second is cheaper, so it wins. Two caveats
favor revisiting:
- The updater as built is idealized: it treats every agreement as a possible echo, which costs it nothing here because each
  agent can always gather enough evidence itself. It throws away genuine corroboration.
- So it should do worse where **corroboration matters**: where each agent's own evidence is too thin to settle the question,
  and above all where evidence is split, so that agents cannot check a claim themselves (stage 4). That is the discriminating
  test, and the natural home of the interpersonalist's case.
