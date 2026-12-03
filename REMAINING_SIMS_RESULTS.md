# Remaining Phase 0 simulations (2 December 2026, evening)

Calibration-scale runs on fresh seeds, tuned parameters. Data in `results/robustness.csv`, `results/bandit_env.csv`,
`results/e11_complementary.csv`, `results/e10_currency.csv`.

## 1. Robustness to the modelling choices set aside
Complete graph, claim sharing, team answer correct (pooled / standing / shared inquiry / idealized updater):

| variant | medium | hard |
|---|---|---|
| decided model | 0.70 / 1.00 / 0.98 / 1.00 | 0.69 / 0.98 / 0.96 / 0.99 |
| no decay (claims accumulate forever) | 0.67 / **0.65** / 0.92 / 0.99 | 0.83 / **0.55** / 0.90 / 0.91 |
| current claims only | 0.96 / 1.00 / 0.98 / 0.97 | 0.98 / 0.98 / 0.97 / 0.92 |
| heard claims keep counting | 0.70 / **0.70** / 0.71 / 1.00 | 0.69 / **0.66** / 0.67 / 0.99 |
| verified bonus 0 or 1 | unchanged | standing 0.97–0.98 |
| hearings take priority every round | 0.70 / 1.00 / 0.97 / 1.00 | 0.69 / 0.96 / 0.92 / 0.99 |
| defeat judged on full beliefs | unchanged | standing 0.98 |

**Standing's advantage over pooling depends on two modelling choices:** that a heard claim is replaced by the agent's own
check (otherwise standing is pooling), and that claims decay (without decay echoes swamp standing too, though shared inquiry
with MR holds at 0.90–0.92). With current claims only, cascades largely vanish (pooling 0.96–0.98), so there is little to
rescue. Robust to the verified bonus, hearing order and how defeat is judged. These sensitivities must be reported.

## 2. Second environment: Zollman's two-armed bandit
Both arms unknown; claim sharing except "data" (Zollman's original); 200 rounds. Team answer correct:

| setting | protocol | cycle | random-8 | complete |
|---|---|---|---|---|
| ε 0.05, 10 trials (isolated vote 0.77) | pooled claims | 1.00 | 0.88 | 0.77 |
| | standing | 0.99 | 0.99 | 0.98 |
| | sophisticated updater | 0.97 | 1.00 | 1.00 |
| | free data | 1.00 | 0.99 | 0.92 |
| ε 0.02, 10 trials (0.65) | pooled claims | 0.95 | 0.63 | 0.57 |
| | standing | 0.84 | 0.82 | 0.83 |
| | sophisticated updater | 0.95 | 0.99 | 0.98 |
| | free data | 0.98 | 0.90 | 0.71 |
| ε 0.05, 2 trials (0.72) | pooled claims | 0.95 | 0.70 | 0.71 |
| | standing | 0.87 | 0.83 | 0.86 |
| | sophisticated updater | 0.91 | 0.98 | 0.99 |
| | free data | 0.99 | 0.94 | 0.80 |

The main pattern replicates: claim cascades on dense graphs; the Zollman effect under free data; standing repairing the
dense graphs. Two differences from Battleship: standing costs accuracy on the cycle, and the sophisticated updater clearly
beats standing in the two harder settings (0.98–0.99 vs 0.83–0.86). Standing's best hearing length was the top of its grid
(h = 4), so it may be under-tuned here.

## 3. E11: complementary reliability
Every agent blurred on a different third of the sectors. Complete graph, medium:
free data: pooled 0.89, reputation 0.89, earned 0.91, standing 0.92, shared inquiry 1.00, updater 0.89;
claims: pooled 0.62, reputation 0.63, earned 0.63, standing 0.99, shared inquiry 0.96, updater 1.00.
Under free data, where standing was predicted idle, it gains a few points when partners see well in different places (and
edges the updater, 0.92 vs 0.89, within about two standard errors); MR's division of sectors gives 1.00.

## 4. E10: currency, not connectivity
A fifth of sweeps degraded (contacts inflated by 0.3); the sweeper's flag is right 80% of the time. Floor agents. Correct
consensus (Decoy lock-in), complete graph: medium: claims 0.53 (0.44), raw data 0.92 (0.07), data + flag 0.92 (0.09),
oracle 0.95 (0.05); hard: claims 0.64 (0.32), raw data 0.79 (0.20), data + flag 0.76 (0.24), oracle 0.85 (0.14).

**The prediction fails as operationalized.** Claims are far worse than raw data (currency matters, as Assaad and Yu found),
but adding the reason (the flag) to the data does not remove the density penalty, and even the true status removes only part
of it. The penalty here comes mainly from the honest Decoys, which no flag about degraded sweeps can catch. A version in
which degradation is systematic (biased toward one Decoy) is the fairer test of "Redeeming Scientific Deliberation."
