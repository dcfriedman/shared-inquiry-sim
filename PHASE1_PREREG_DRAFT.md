# Phase 1 preregistration (draft for review)

Shared inquiry in agent teams (Paper 2). Draft of 2 December 2026, written from design doc v2.0. Not yet registered: the authors choose the registry (e.g. OSF) and approve every item marked **[decision]**.

## 1. Purpose and status

Phase 1 tests rules for whom a team of agents verifies and when it commits, at a fixed budget. It runs on real inquiry tasks, with Jev deciding over evidence that a small LLM extracts once per item (Version A), plus an LLM confirmation tier. Phase 0, the simulation, was exploratory: several modelling choices were made after exploratory runs (see DEFENSES.md). Phase 1 is confirmatory. Everything below is fixed before any confirmatory episode is run.

## 2. What Phase 0 changes about Phase 1

Four Phase 0 results shape this registration:

- **The advantage is conditional on testimony that overreaches.** In simulation, shared inquiry helps only where claims carry conclusions beyond their grounds. Phase 1 therefore measures how agents actually take up teammates' claims (section 7.1). This is an estimate, not a hypothesis test.
- **The strongest rival is an echo-discounting individualist.** It counts agreement on a suspect once, uses testimony lightly and lets a final vote do the corroborating. It tied or beat shared inquiry in both corroboration tests. Phase 1 adds it as a code-level baseline (section 4) **[decision]**.
- **Team-level and member-level outcomes come apart.** Both are reported for every condition.
- **Power.** The sample sizes in section 6 come from a power simulation using Phase 0 effect sizes, shrunk.

## 3. Tasks and items

- **Task 1: fault localization.** Defects4J faults with injected flakiness, either honest (random low-rate failures) or deceptive (bursts on innocent methods).
- **Task 2: multi-hop claim verification.** HoVer or FEVER, fixed in the pilot. The corpus is split across agents and includes misleading documents.
- **Task 3: HiddenBench.** The 65 official tasks, with 9 agents and with 4.

**Item split.** Pilot, calibration and tuning items are disjoint from confirmatory items.

**Contamination.** A fault that a single agent localizes without running tests is dropped. This is decided in the pilot, before confirmatory runs.

## 4. Conditions

**Peer conditions.** The rule for verifying a teammate's suspect is none, random, reputation-gated or automatic. Each is crossed with plan sharing on or off, giving eight peer conditions. These run in two architectures: a group chat, and three teams of three.

**Commitment.** The Harman gate in the automatic conditions; a confidence threshold elsewhere. In the D13 block, the commitment rule is crossed with the conditions.

**Rivals.**
- Orchestrator: assigns what to test, assigns reviewers, or both.
- Self-written protocol.
- Fact forwarding and gated blackboard (Tasks 2 and 3).
- Challenger defense.
- Trust-weighted aggregation.
- **New: echo-discounting aggregator [decision].** Agents work independently. The harness counts agreement on each suspect once per round and applies a tuned light weight to teammates' suspects. The team answer is a plurality vote.

**Baselines.** Independent majority vote; pass@n of isolated agents at the team's budget; a single agent with the whole budget.

**Tuning parity.** Every condition is tuned by the same procedure, on calibration items, with the same budget for prompt and parameter search.

## 5. Hypotheses

**Confirmatory family** (Holm correction at family α = 0.05):

- **D1.** At matched budget, automatic verification with plan sharing beats independent vote and broadcast-and-vote. On Tasks 2 and 3 it also exceeds pass@n of isolated agents. This is two-sided superiority, tested against vote on each task.
- **D2.** Plan sharing does not make automatic verification costlier per correct answer than broadcast-and-vote, coordination tokens included. One-sided non-inferiority on correct answers per $1k, margin 10% **[decision: margin]**.
- **D3.** Automatic beats reputation-gated verification (superiority). Reputation-gated is equivalent to random at matched volume (TOST, ±5 points).
- **D8.** Shared inquiry among peers is not inferior to the orchestrator: one-sided, margin 5 points, Task 1.
- **D13.** On HiddenBench the Harman gate is not inferior to the hard gate. On Task 1 it is not inferior to the confidence threshold. One-sided, margin 5 points.

**Secondary hypotheses** (reported with intervals, no confirmatory claim): D4–D7, D9–D12, as in design v2.0.

**D7 (prediction from simulation).** The simulated ranking predicts the agent ranking: automatic with plan sharing and automatic alone at the top; then random; then reputation-gated and broadcast-and-vote. The echo-discounting aggregator is predicted to be within 5 points of automatic verification. This prediction is stated here because Phase 0 makes it the likeliest place for the thesis to fail.

## 6. Sample sizes and power

Episodes are paired by item and seed across conditions. Power comes from simulation (Phase 0 effects, item difficulty with logit sd 1.5, α = 0.01 per test, 90% power).

| test | data | planned paired episodes | detectable effect |
|---|---|---|---|
| D1, D3 | Task 1 | 360 per cell (60 faults × 3 seeds × 2 flakiness) | about half the simulated effect (+0.12–0.14) |
| D1 | Task 3 | 195 per cell (65 tasks × 3 seeds) | about two thirds of the simulated effect |
| D8 | Task 1 | about 1,900 for the shared inquiry and orchestrator cells | margin 5 points, true difference 0 |
| D13 | Task 3 and Task 1 | 195 and 360 | about a third of the simulated effect |

**Caveat.** The simulation treated paired episodes as independent items. Repeated seeds on the same fault are correlated, so 1,900 episodes from 60 faults would overstate power. **[decision]** Either draw D8's episodes from a larger fault pool (about 400 Defects4J faults × 5 seeds, contamination-screened), or rerun the power simulation with the pilot's item-level correlation and raise the seed count accordingly. The pilot's variance estimates are used to recheck every row before registration.

## 7. Outcomes

### 7.1 Measured before the hypothesis tests: claim uptake

For each heard claim, record the hearer's confidence in the claimed suspect before and after hearing it, together with the evidence the claim reports. The uptake coefficient is the change in confidence beyond what the reported evidence warrants, estimated per condition and per model.

This is an estimate with an interval, not a test. It places the agents in a region of the Phase 0 cascade map: overreaching claims (the region where the simulation finds an advantage for shared inquiry) or calibrated ones (little to rescue). The interpretation of D1–D3 is conditioned on it as written here:
- If uptake is calibrated, a null on D1 is the predicted result, not a refutation.
- If uptake overreaches, a null counts against the thesis.

### 7.2 Primary and secondary outcomes

**Primary.** The team answer is correct: the faulty method is named, the claim is correctly judged, or the HiddenBench option is right.

**Secondary.**
- Member accuracy (the share of agents whose own final answer is correct).
- Cost per correct answer (test runs, tokens split into work, waiting and negotiation, dollars).
- Coordination share.
- Capture rate under a compromised agent.
- Time to commitment.
- Degradation on scaffold removal (D11).
- Position on the equal-budget ladder.

## 8. Analysis

**Superiority.** Mixed-effects logistic regression on the primary outcome, with condition as a fixed effect and random intercepts for item, and for seed nested in item. The confirmatory test is the condition contrast named in each hypothesis. Robustness check: a McNemar test on paired episodes.

**Non-inferiority and equivalence.** Paired risk differences with item-clustered standard errors. Tests are one-sided at the Holm-adjusted level. The margins are those in section 5.

**Ladder.** Each condition is graded against one agent, V(n) and T(n) at the budget it actually spent, with coordination charged. Margins are split into an accuracy term and a cost term.

**Missing data.** An episode that fails because of the harness (API error, timeout) is rerun with the same seed, up to two times, and otherwise excluded and reported. There are no other exclusions.

**Stopping.** Fixed sample sizes, with no optional stopping or interim looks at confirmatory outcomes.

## 9. Deviations

Every deviation from this registration is listed in the paper with its reason and its effect on the results. Analyses not listed here are labelled exploratory.

## 10. Open decisions before registration

1. Whether to add the echo-discounting aggregator as a rival, and whether its comparison with automatic verification should be confirmatory. (Recommended: yes, and secondary, since Phase 0 already predicts a tie.)
2. D2's margin.
3. D8's item pool versus seed count.
4. The registry, and whether to register Version A and Version B blocks together.
5. Whether the pilot (capability, variance, contamination) is reported in the registration or as a separate amendment before confirmatory runs.
