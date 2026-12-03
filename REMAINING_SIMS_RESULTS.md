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

## 4b. E10, fairer version: systematic instrument error (`results/e10_fair.csv`)
The first E10 degraded sweeps at random, so the flag only filtered noise, while the density penalty came from honest Decoys.
In this version the error is systematic: half the sweeps of one Decoy are degraded (contact rate 0.4 to 0.7), so uncorrected
results make it look better than the Prize (0.55 vs 0.50 on average). The sweeper's flag about its instrument is right 80% or
95% of the time. Floor agents. Correct consensus (Decoy lock-in):

| | cycle | random-4 | random-8 | complete |
|---|---|---|---|---|
| medium: claims | 0.06 (0.46) | 0.16 (0.82) | 0.22 (0.77) | 0.27 (0.72) |
| medium: raw data | 0.00 (0.29) | 0.02 (0.67) | 0.08 (0.86) | 0.22 (0.78) |
| medium: raw data + flag (80%) | 0.39 (0.00) | 0.59 (0.01) | **0.81 (0.05)** | **0.79 (0.20)** |
| medium: raw data + flag (95%) | 0.84 (0.00) | 0.95 (0.00) | 0.97 (0.01) | 0.93 (0.07) |
| medium: true status public (oracle) | 0.72 (0.00) | 0.91 (0.00) | 0.97 (0.00) | 0.93 (0.06) |
| hard: raw data | 0.00 (0.98) | 0.01 (0.99) | 0.03 (0.97) | 0.09 (0.91) |
| hard: raw data + flag (80%) | 0.07 (0.05) | 0.13 (0.17) | 0.29 (0.38) | 0.47 (0.51) |
| hard: raw data + flag (95%) | 0.50 (0.00) | 0.75 (0.00) | 0.85 (0.03) | 0.77 (0.23) |

**What it shows.** When results are systematically misleading, exchanging raw results converges on the error as surely as
exchanging conclusions does: lock-in of 72–98% on dense graphs. Transmitting the reason that bears on the result's significance
(the instrument flag) removes most of the lock-in, and with it the density penalty reverses: denser networks do better,
because they pool more corrected evidence. An accurate flag comes close to the oracle. This supports the currency thesis of
"Redeeming Scientific Deliberation": premature convergence on error depends on what is exchanged, and exchanging contextualizing
reasons lets more communication help rather than hurt. Caveat: the flag is information the receivers otherwise lack, so this
shows that reason-exchange carries that information, not that reasons help beyond the information they carry.

## 6. How a claim enters belief (`scripts/claim_entry*.py`)
Default: a claim adds pseudo-contacts only (κ·conf), i.e. it is read as strong evidence that the claimed sector is the Prize.
Two weaker readings:
- **pings**: a claim adds pseudo-pings at the Prize rate (contacts and misses). This produces **no cascade problem at any κ
  (2–64)**: pooled is 0.99–1.00 on every graph. A claim can then pull a Decoy's estimate up to the Prize rate but never above it.
- **estimate**: a claim conveys the claimer's own estimate of its lead's rate. No cascades at κ ≤ 16; at κ = 64 pooled falls to
  0.78 on the complete graph (lock-in 0.14). In that regime (medium, tuned stage 5 parameters, team correct (lock-in)):

| | random-8 | complete |
|---|---|---|
| pooled | 0.84 (0.07) | 0.78 (0.14) |
| standing | 0.99 (0.00) | 0.94 (0.00) |
| standing + MR (SI) | 0.99 (0.00) | 0.98 (0.00) |
| sophisticated updater | 0.98 (0.00) | 0.98 (0.00) |

**What it shows.** The ordering replicates whenever there is a cascade problem to solve, and SI now ties the idealized
updater. But the size of the bottleneck regime depends on reading claims as overclaiming: cascades need claims that make a
sector look better than the claimer's own evidence warrants. So the paper's claim must be conditional: *where* testimony
carries conclusions that outrun their grounds (as Zollman-style models assume and as the cascade literature suggests),
standing and SI defuse it.

## 7. H7 with the corrected hard gate (`results/h7_hardgate.csv`)
Old hard gate: settled once no disagreeing claim was unheard (too early, 0.73–0.78). Corrected: an agent settles only when it
is confident, no live claim disagrees, and it holds every neighbour's evidence. Under free data it holds it already. Otherwise
it asks one neighbour per round for its data on every sector (cost 0.2 sweeps) and needs a reply from each neighbour within
the last *degree* rounds. Shared evidence, medium level, team correct / budget:

| | threshold | Harman gate | hard gate |
|---|---|---|---|
| free data, complete: pooled | 0.90 / 0.41 | 0.91 / 0.44 | 0.91 / 0.46 |
| free data, complete: standing | 0.94 / 0.36 | 0.92 / 0.38 | 0.94 / 0.36 |
| claims, complete: pooled | 0.66 / 0.48 | 0.65 / 0.50 | 0.83 / 0.32 |
| claims, complete: standing | 0.81 / 0.38 | 0.89 / 0.42 | 0.97 / 0.31 |
| claims, complete: updater | 0.95 / 0.89 | 0.99 / 0.91 | 1.00 / 0.36 |

**What it shows.** Under free data the hard gate costs little more than the Harman gate: the predicted waste is real but small
(budget 0.46 vs 0.44 for pooling). Under claims the hard gate *wins* on accuracy and budget. The reason is that its asks are a
data channel: an agent that collects every neighbour's raw counts has left the claims regime. This is the E10 lesson again (the
currency matters), not a vindication of closure-by-protocol. H7 as stated (the hard gate wastes budget under shared evidence)
gets only weak support. The fair comparison under claims would charge a full data dump at its real cost, which is a free
parameter (sensitivity to be run).

## 8. Hard gate: ask only when needed, and the cost of a data request (`results/hardgate_cost.csv`)
Revised: an agent requests a neighbour's full data only when it is confident and some neighbour's data is stale (not every
round). A request can now also cost rounds of the agent's own sweeping (0, 0.5, 1, 2, 4). Claims, medium, team correct / budget:

| | threshold | Harman | hard (cost 0) | hard (cost 4) |
|---|---|---|---|---|
| complete: pooled | 0.68 / 0.47 | 0.70 / 0.49 | 0.74 / 0.96 | 0.69 / 0.94 |
| complete: standing | 0.80 / 0.38 | 0.84 / 0.43 | 1.00 / 0.84 | 1.00 / 0.88 |
| complete: updater | 0.96 / 0.89 | 0.97 / 0.92 | 0.99 / 1.00 | 1.00 / 1.00 |
| random-8: standing | 0.94 / 0.52 | 0.98 / 0.58 | 1.00 / 0.84 | 1.00 / 0.84 |

The hard gate now spends nearly the whole budget (0.84–1.00, about twice the Harman gate's), as H7 predicted, and buys a little
accuracy with it. The cost of a request barely matters. This replaces section 7's reading: with asks made only when needed, the
hard gate is a slow, expensive, slightly more accurate rule, not a data channel. H7 (Harman gate near the best at lower cost)
is supported on cost, not on accuracy.

## 9. Mutual Responsiveness parameter map (`results/mr_map.csv`)
Shared inquiry with tuned h; coordination cost γ × weight of a partner's verdict ρ. Team correct (median rounds to a lasting
right answer).
- **Claims, complete graph** (standing alone: 1.00): accuracy stays at 0.98–1.00 for γ ≤ 0.1, falling to 0.92–0.99 at γ = 0.5.
  Speed improves with ρ (γ = 0.1: 22 rounds at ρ = 0 to 16 at ρ ≥ 0.5) and worsens with γ (ρ = 0.5: 16 to 22).
  So verdict sharing buys speed at a small accuracy cost, and coordination costs both.
- **Free data, random-8:** everything at 1.00 in 3–5 rounds; MR has nothing to add at this setting.

H6 at the fixed γ = 0.1: shared inquiry matches standing on accuracy and is faster. The break-even γ for accuracy (within 0.02
of standing) is about 0.25.

## 10. Where the cascade regime begins (`results/claim_map.csv`)
Complete graph, claims, medium; protocols tuned at κ = 2 and not retuned per κ. Team correct:

| κ | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|---|---|
| contacts: pooled | 0.97 | 0.87 | 0.74 | 0.53 | 0.42 | 0.36 | 0.33 | 0.30 |
| contacts: standing | 1.00 | 1.00 | 1.00 | 0.93 | 0.54 | 0.23 | 0.18 | 0.17 |
| contacts: shared inquiry | 0.97 | 0.98 | 0.99 | 0.98 | 0.97 | 0.90 | 0.56 | 0.29 |
| contacts: updater | 1.00 | 0.99 | 1.00 | 1.00 | 0.99 | 0.97 | 0.84 | 0.42 |
| estimate: pooled | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.97 | 0.92 | 0.81 |
| estimate: standing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.95 |
| estimate: shared inquiry | 0.97 | 0.97 | 0.96 | 0.99 | 0.99 | 0.97 | 0.99 | 0.97 |
| estimate: updater | 0.97 | 0.98 | 1.00 | 1.00 | 0.99 | 0.97 | 0.99 | 0.97 |

**What it shows.** The cascade regime begins at κ ≈ 1 when claims overreach (contacts) and only at κ ≥ 16–32 when they convey
estimates. Inside it, the protocols separate sharply:
- Standing alone breaks down once echoes are strong (κ ≥ 8), falling below pooling.
- Shared inquiry holds up to κ = 16.
- The updater lasts longest.

Caveat: no protocol was retuned per κ, which hurts the hearing levels most (h was tuned at κ = 2). Mutual Responsiveness is what
keeps shared inquiry robust as testimony gets stronger, which is the clearest evidence yet that the two conditions are
complementary.

## 11. Power for the Phase 1 confirmatory tests (`scripts/power.py`, `results/power.csv`)
Paired by item, item difficulty with logit sd 1.5, baseline accuracy 0.60, α = 0.01 per test (Bonferroni over five), 90% power.
Paired episodes needed:

| test | full sim effect | half | quarter | 15% |
|---|---|---|---|---|
| D1 shared inquiry vs vote (sim +0.28) | 60 | 360 | 1,440 | >1,920 |
| D3 automatic vs reputation (sim +0.24) | 90 | 360 | 1,440 | >1,920 |
| D13 Harman vs confidence, hidden profile (sim +0.52) | 30 | 90 | 360 | 960 |
| D8 non-inferiority to orchestrator, margin 0.05, true diff 0 | 1,920 | | | |

**What it shows.** Version A's 360 paired episodes per cell on Task 1 detect D1 and D3 if LLM effects are at least half the
simulated ones. They do not detect quarter-sized effects. D8 as written (5-point margin) needs about 1,900 episodes, so either
the margin goes to 10 points or D8 becomes secondary. HiddenBench (195 episodes per cell) powers D13 down to about a third of
the simulated effect.

## 12. Anchoring κ to advice-taking data (`scripts/kappa_anchor.py`, `results/kappa_anchor.csv`)
Judge-advisor studies find people move about 20–30% toward one advisor's estimate (50% would be equal weighting). In the model,
one neighbour's standing claim contributes κ·c/(1−δ) pseudo-observations at steady state. Weight of advice = that over (itself
plus the hearer's own evidence on the sector). Bracketing own evidence between the per-sector average and the evidence on the
hearer's own lead, a weight of 0.3 implies:

| round | κ range for weight of advice 0.3 |
|---|---|
| 10 | about 0.3–3 |
| 20 | about 0.6–7 |
| 40 | about 1–13 |

Central values are about 1–5. Weights of 0.2 and 0.5 shift this by roughly ×0.6 and ×2.3.

**What it shows.** Human-like advice-taking puts κ at about 1–5. If a claim counts as strong evidence for the claimed option
(contacts), that is inside the cascade regime, which begins near κ = 1. If a claim conveys the advisor's estimate, it is far
outside it (cascades only from κ ≈ 16–32). The empirical question is therefore *what a claim is taken to assert*, not how much
weight it gets.

## 13. Retuned cascade map (`results/retune_kappa.csv`, `results/retune_kappa_updater.csv`): corrects section 10
Every protocol retuned at each κ (stage 5 grids; the updater's grid extended downward because its optimum sat at the edge).
Complete graph, claims, medium, team correct:

| | κ = 1 | 2 | 4 | 8 | 16 | 32 | estimate 16 | 32 | 64 |
|---|---|---|---|---|---|---|---|---|---|
| pooled | 0.83 | 0.67 | 0.48 | 0.39 | 0.34 | 0.30 | 0.97 | 0.91 | 0.79 |
| standing | 1.00 | 0.99 | 0.99 | 1.00 | 0.98 | 0.99 | 1.00 | 0.98 | 0.99 |
| shared inquiry | 0.99 | 1.00 | 0.98 | 0.99 | 0.97 | 0.96 | 0.99 | 0.99 | 0.99 |
| updater | 1.00 | 1.00 | 1.00 | 1.00 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 |

**Correction.** Section 10's finding that standing alone fails from κ = 8 while shared inquiry holds was an artifact of using
parameters tuned at κ = 2. Retuned, standing holds at 0.98–1.00 at every κ, and so does shared inquiry. The claim that Mutual
Responsiveness is what keeps shared inquiry robust to strong testimony is withdrawn.

The updater stays at 0.99–1.00 by shrinking its testimony weight as κ grows (to 0.01 at κ ≥ 16): it simply stops listening
and lets the final vote corroborate. This is the strategy from the corroboration tests again. Pooling has no such dial, which
is why it is the only protocol that fails.

## 14. Rubber-stamp hearings (`results/rubber_stamp.csv`)
A share 1 − q of agents rubber-stamp: their hearings are marked done, but the claim keeps counting at full weight. Team correct:

| | q = 1 | 0.75 | 0.5 | 0.25 | 0 | pooled |
|---|---|---|---|---|---|---|
| κ 2, complete: standing | 1.00 | 0.99 | 0.95 | 0.94 | 0.65 | 0.72 |
| κ 2, complete: shared inquiry | 0.99 | 0.94 | 0.86 | 0.69 | 0.70 | 0.72 |
| κ 4, complete: standing | 0.94 | 0.94 | 0.89 | 0.85 | 0.51 | 0.48 |
| κ 4, complete: shared inquiry | 0.97 | 0.96 | 0.84 | 0.72 | 0.48 | 0.48 |
| κ 4, random-8: standing | 0.99 | 0.98 | 0.95 | 0.86 | 0.71 | 0.66 |

**What it shows.**
- **Standing degrades gracefully.** With half the agents rubber-stamping it keeps most of its advantage; it collapses to pooling
  only when nobody really checks.
- **Shared inquiry degrades faster.** Shared verdicts spread rubber-stamped "hearings" to partners, who then treat the claim as
  heard. At q = 0.25 on the complete graph it falls to pooling or below.

Mutual Responsiveness amplifies whatever quality hearings have. For LLM teams this is the main risk to test: if hearings are
nod-throughs, verdict sharing makes things worse, not better.

## 15. Dynamic networks (`results/dynamic_net.csv`)
The network is redrawn every 20, 10, 5 or 2 rounds (random-8). The realistic updater's map never updates, updates after 5
rounds, or is always current. **Null:** every protocol except pooling scores 0.98–1.00 at κ = 2 and 4, whatever the rewiring
rate. Pooled stays at 0.65–0.86. A stale map costs the realistic updater nothing here, consistent with the map test (a changing
map costs time, not accuracy). Dynamic networks do not add support for the ecological argument; only missing knowledge
(partial maps) does.

## 16. Environment sweep, Rosenstock-style (`results/env_sweep.csv`)
One parameter at a time from the medium baseline; claims, κ = 2; stage 5 parameters (not retuned). Team correct, random-k /
complete:

| setting | pooled | standing | shared inquiry | updater |
|---|---|---|---|---|
| baseline | 0.84 / 0.72 | 1.00 / 1.00 | 0.99 / 0.99 | 1.00 / 1.00 |
| gap 0.025 | 0.46 / 0.47 | 0.71 / 0.71 | 0.63 / 0.60 | 0.74 / 0.71 |
| gap 0.05 | 0.63 / 0.59 | 0.94 / 0.92 | 0.80 / 0.80 | 0.94 / 0.94 |
| gap 0.2 | 0.96 / 0.89 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 1 ping | 0.41 / 0.36 | 0.86 / 0.67 | 0.82 / 0.79 | 0.90 / 0.86 |
| 20 pings | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 6 agents | 0.78 / 0.79 | 0.97 / 0.98 | 0.93 / 0.90 | 0.98 / 0.97 |
| 50 agents | 0.95 / 0.40 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |
| 20 rounds | 0.84 / 0.65 | 0.81 / 0.60 | 0.87 / 0.82 | 0.95 / 0.95 |
| 120 rounds | 0.51 / 0.37 | 1.00 / 1.00 | 0.99 / 0.99 | 1.00 / 1.00 |

**What it shows.**
- **Standing beats pooling in every setting but one:** short horizons, where it ties or loses.
- **The updater ties or beats both everywhere.**
- **The problem pooling causes grows with size and time.** Pooling collapses on large dense groups (0.40 at 50 agents) and
  over long horizons (0.37 at 120 rounds), while standing does not.
- **Shared inquiry's trade-off.** It beats standing when time is short (20 rounds: 0.82 vs 0.60 on the complete graph), which
  is MR's speed showing. It loses when the gap is small (0.80 vs 0.94), where dividing and sharing verdicts cost accuracy.
- **Easy problems leave nothing to rescue** (20 pings, gap 0.2).

The qualitative ordering (social protocols with hearings ≫ pooling; updater ≥ hearings) is robust across the sweep, which is
what the Rosenstock standard asks for.

## 17. The combination test: distributed evidence, no final vote, acting midstream (`results/combination_test.csv`)
Split evidence (hidden profile with a misleading survey), claims, κ = 2, settling threshold tuned per protocol on member
accuracy. Members right at the end / team right / share of agent-rounds acting on the Prize / budget:

| | random-8 | complete |
|---|---|---|
| isolated | 0.22 / 0.03 / 0.20 / 0.99 | same |
| pooled, Harman gate | 0.03 / 0.01 / 0.01 / 1.05 | 0.00 / 0.00 / 0.00 / 1.00 |
| pure individualist (updater, threshold) | 0.22 / 0.06 / 0.19 / 0.91 | 0.24 / 0.08 / 0.21 / 0.91 |
| updater + Harman gate (hybrid) | **0.60 / 0.74 / 0.51** / 1.04 | **0.58 / 0.67 / 0.51** / 0.98 |
| standing + Harman gate | 0.54 / 0.69 / 0.42 / 0.92 | 0.49 / 0.53 / 0.36 / 0.84 |
| shared inquiry + Harman gate | 0.52 / 0.67 / 0.41 / 0.96 | 0.51 / 0.61 / 0.40 / 0.86 |

**What it shows.**
- **Pure individualism fails.** Insulate-then-aggregate does no better than isolated agents (members 0.22–0.24, team
  0.06–0.08). When evidence is distributed, the duty to ask partners for evidence that could overturn one's answer (the
  Harman gate) is indispensable.
- **With that duty, the hybrid beats standing and shared inquiry** on members, team and acting midstream, by 5–15 points. It
  also spends more budget; per unit of budget, the hybrid and standing tie (about 0.58 members per unit budget for both).
- **Standing has lower regret** (0.11–0.12 vs 0.13–0.14): it searches better sectors along the way, but ends on the Prize less
  often.

The component of shared inquiry doing the work under distributed evidence is the interpersonal settling norm, not hearings.

## 18. Speed where Zollman's effect fails (`results/speed_rosenstock.csv`)
Every protocol retuned per setting (accuracy first, ties broken by speed); complete graph. Team correct, median rounds:

| setting | pooled | standing | shared inquiry | updater |
|---|---|---|---|---|
| κ 2 | 0.70, 6 | 1.00, 10 | 0.96, 10 | 1.00, 9 |
| κ 8 | 0.44, 3 | 0.99, 13 | 0.97, 21 | 1.00, 8 |
| κ 32 | 0.37, 3 | 0.98, 22 | 0.96, 15 | 1.00, 8 |
| easy (gap 0.2) | 0.88, 5 | 1.00, 7 | 1.00, 6 | 1.00, 5 |
| rich (20 pings) | 0.98, 8 | 1.00, 8 | 0.98, 6 | 1.00, 5 |
| large (50 agents) | 0.59, 3 | 1.00, 8 | 1.00, 5 | 1.00, 6 |

**The prediction fails.** The updater is never slower; it is the fastest or near it everywhere. The reason corrects the
"Zollman internalized" description: the tuned updater does not turn testimony down to nothing. Its effective weight (κ times
its testimony weight) stays roughly constant at about 0.2–0.4 as κ varies (2 × 0.18; 8 × 0.03; 32 × 0.01). It normalizes each
claim to a fixed modest weight and counts it once. That caps redundant agreement without cutting off information, so it loses
no speed. Standing is the protocol that slows under strong testimony (22 rounds at κ 32).

## 19. Mixed speakers (`results/mixed_speakers.csv`)
A share of agents overclaim (claims enter as certainty), the rest report estimates; hearers don't know which. Retuned per
share. Team correct, random-8 / complete:

| | none | 20% | 50% | all |
|---|---|---|---|---|
| κ 16: pooled | 0.99 / 0.97 | 0.62 / 0.54 | 0.46 / 0.36 | 0.43 / 0.38 |
| κ 16: standing | 0.99 / 1.00 | 1.00 / 0.99 | 0.99 / 0.98 | 1.00 / 0.99 |
| κ 16: shared inquiry | 0.99 / 0.97 | 0.98 / 0.98 | 0.98 / 0.97 | 0.99 / 0.97 |
| κ 16: updater | 1.00 / 1.00 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |

(κ 4 is similar.) **The prediction fails.** One modest, count-once weight handles a mix of overclaimers and calibrated
speakers as well as checking does. Even a fifth of overclaimers is enough to wreck pooling.

## Summary of 17–19
All three predictions against the individualist failed, except that pure individualism (no duty to ask) collapses under
distributed evidence. The strongest rival is now precisely characterized:
- **count each claim once,**
- **at a fixed modest effective weight,**
- **and ask partners for possibly decisive evidence before settling.**

The last is interpersonal; the first two are not. Against that rival, hearings (Directed Openness) add nothing in this model,
and the settling norm is what any successful protocol needs.

## 20. Stage 10: four general-interest tests (raw output in `results/s10_[abcd].log`)

### A. Consultation scope before commitment
Distributed evidence; threshold tuned per cell. Members right, random-8 / complete. Equally reliable partners (mixed
reliability is within ±0.03):

| uptake | inclusive | track-record-gated | VOI, tuned for accuracy | VOI, tuned for efficiency (budget) |
|---|---|---|---|---|
| pooled | 0.03 / 0.00 | 0.03 / 0.00 | 0.03 / 0.00 | 0.02 / 0.00 |
| count-once | 0.58 / 0.56 | 0.59 / 0.56 | 0.64 / 0.62 | 0.52 / 0.51 (0.85) |
| hearings | 0.56 / 0.52 | 0.52 / 0.51 | 0.54 / 0.54 | 0.38 / 0.33 (0.40) |
| hearings + MR | 0.52 / 0.49 | 0.50 / 0.51 | 0.55 / 0.52 | 0.37 / 0.33 (0.40) |

**What it shows.**
- **The accuracy-maximizing consultation policy is (near-)inclusive.** VOI tuned for accuracy picks p = 0.02–0.05: consult
  wherever an unexamined option has even a few percent chance of beating your answer.
- **Gating consultation by track record never helps**, even when a third of partners are unreliable (0 to −4 points).
- **Selective, efficiency-tuned consultation** saves budget at a cost of 6–20 points.
- **Consultation does not rescue pooled uptake.** Echoed claims swamp the evidence the agent asks for.

### B. Assertion norms and cascades
Shared evidence; all agents commit under the settling norm. Team correct, complete graph (random-8 similar or better):

| uptake, κ | estimates only | free (conclusions) | confidence-gated | commitment-gated |
|---|---|---|---|---|
| pooled, κ 2 medium | 1.00 | 0.69 | 0.99 | 0.98 |
| pooled, κ 8 medium | 0.99 | 0.40 | 0.95 | 0.97 |
| pooled, κ 8 hard | 0.98 | 0.45 | 0.93 | 0.95 |
| hearings, κ 8 medium | 1.00 | 0.61 | 0.99 | 1.00 |
| hearings + MR, κ 8 medium | 0.98 | 0.60 | 0.98 | 0.97 |
| count-once, κ 8 medium | 1.00 | 0.98 (18 rounds) | 0.99 | 0.99 |

**What it shows.** Cascades are a product of the assertion norm. When agents assert conclusions only after reaching high
confidence or after committing under the settling norm, cascades almost vanish for every uptake rule, pooling included.
Commitment-gating and confidence-gating do about equally well when evidence is shared. Count-once uptake is robust even to free
assertion but pays in speed. With free assertion and κ 8, the hearing protocols (untuned here) fail too.

### C. Coverage knowledge: how agents know whom to consult
Distributed evidence; threshold tuned. Members right (budget), random-8 / complete:

| uptake | told who observes what | learned from announced plans | inferred from silence |
|---|---|---|---|
| count-once (no plan sharing) | 0.58 / 0.56 (0.92) | 0.23 / 0.23 (0.80) | 0.48 / 0.47 (0.82) |
| hearings (no plan sharing) | 0.56 / 0.52 (0.93) | 0.18 / 0.14 (0.30) | 0.44 / 0.34 (0.42) |
| hearings + MR (plan sharing) | 0.52 / 0.49 (0.90) | **0.44 / 0.44 (0.59)** | 0.44 / 0.38 (0.45) |

**What it shows.** Without being told who holds what, agents must learn it or infer it.
- **Plan sharing makes the settling norm workable.** Agents that announce plans (MR) can satisfy the norm at about 85% of the
  told-accuracy and two thirds of the budget.
- **Agents without plan sharing are nearly helpless on this route.** They score 0.14–0.23 unless they fall back on inferring
  from silence.
- **Inference from silence is a serviceable but costly substitute** (0.34–0.48).
- **Per unit budget, plan sharing is the most efficient way to satisfy the norm:** about 0.75 members per unit, against 0.57
  for count-once with silence.

This is Mutual Responsiveness's first substantive epistemic contribution beyond speed.

### D. Testimony as agenda-setting
A claim blocks commitment until tested or defeated, with no change to uptake. Adds nothing beyond the settling norm (within
±0.03 everywhere). The settling norm itself is decisive under distributed evidence (count-once: 0.07 → 0.63–0.76 team) and
nearly idle under shared evidence.
Caveat: in these shared-evidence runs the hearing protocols use untuned parameters with settling, and fail at κ 8 (0.52–0.82),
unlike the retuned runs without settling (section 13).

## 21. Assertion norms under distributed evidence (`results/s11_assert_split.csv`)
Hidden profile; everyone commits under the settling norm; threshold tuned per cell. Members right, complete graph (random-8
similar):

| uptake, κ | estimates only | free (conclusions) | confidence-gated | commitment-gated |
|---|---|---|---|---|
| pooled, κ 2 | 0.62 | 0.00 | 0.66 | 0.63 |
| pooled, κ 8 | 0.61 | 0.00 | 0.61 | 0.63 |
| count-once, κ 8 | 0.60 | 0.50 | 0.61 | 0.64 |
| hearings, κ 8 | 0.59 | 0.49 | 0.60 | 0.60 |
| hearings + MR, κ 8 | 0.55 | 0.47 | 0.56 | 0.54 |

**What it shows.**
- **The prediction fails.** Commitment-gated assertion does not beat confidence-gated assertion even when evidence is
  distributed (differences within ±0.04). Any entitlement gate on asserting conclusions works.
- **Free assertion is the failure.** It is catastrophic for pooled uptake (0.00) and costs every other uptake rule 3–15 points.
- **With a gated assertion norm and the settling norm, plain pooled uptake does as well as any uptake rule** (0.61–0.69
  members). Once assertion and closure are governed, the uptake rule hardly matters.

## 22. Hearing protocols retuned with the settling norm on (`results/s11_retune_settle.csv`)
Shared evidence, claims as conclusions; hearing count, verified bonus and threshold tuned jointly. Team correct (members),
complete graph:

| | κ 2 | κ 8 |
|---|---|---|
| pooled | 0.66 (0.64) | 0.38 (0.37) |
| count-once | 1.00 (0.79) | 1.00 (0.82) |
| hearings | 0.99 (0.82) | 0.94 (0.72) |
| hearings + MR | 0.99 (0.72) | 0.93 (0.64) |

**What it shows.** Stage 10's failure of the hearing protocols at κ 8 with settling (0.52–0.82) was mostly a tuning artifact.
Retuned, they reach 0.93–0.96, still a few points behind count-once uptake.
