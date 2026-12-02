# Stage 4 (in progress): split evidence

Built: the split-evidence regime (`split=True` in `siq/inquiry.py`). Each agent's instrument reads one third of the sectors
(view = agent index mod 3, so every closed neighbourhood on every graph covers all three views); a common survey, seen by
everyone, favours one Decoy (8 contacts, 4 misses) over the Prize (2, 6); a hearing of a claim about a sector the agent
cannot read is given by asking the claimant for its own contact counts on that sector.

## First result (smoke test, medium level, 600 runs)
| | random-8 | complete |
|---|---|---|
| isolated agents: one / vote / pass@15 | 0.05 / 0.00 / 0.58 | |
| claims: pooled, standing, sophisticated, Thompson, institution | team 0.00 for all | team 0.00 for all |
| free data: pooled | 0.89 | 0.85 |
| free data: standing | 0.94 | 0.93 |

Under claim sharing, **every protocol fails**, standing included. In a hidden profile the shared survey gives everyone the
same Decoy lead. Nobody disagrees, so standing (which owes hearings to *disagreeing* claims) never asks, and the evidence
only some agents hold never moves. (Some agents' leads are sectors they cannot even read.) Under free data sharing the evidence
flows by itself and pooling works.

## What this means
The remedy for a hidden profile is not hearing disagreement but **seeking outstanding evidence before settling, even when
partners agree**. That is the settling norm (Harman gate), the H7 mechanism, and the design already places H7's test in the
split regime. Stage 4 therefore needs the settle action and the settling rules, with the Harman gate implemented as an
evidence-seeking rule: before settling, an agent asks partners who can read sectors it cannot (above all its own lead) for
their counts, if those counts could change its answer.

## Update: settling rules built (same day)

Next (done below): settle action with a cost of delay; settling rules (threshold, hint, Harman gate, unanimity, hard gate); outcomes
(correct answers per budget, ladder level 3, premature and late settling).

## Settling rules: first calibration (complete graph, claim sharing, split evidence, 300 runs)
Built: a settle action (a settled agent stops sweeping; its answer is fixed; the team answer is the plurality of answers;
budget = share of sweeps actually made, plus asks at 1/5 of a sweep), and five settling rules: confidence threshold, hint
(demands more confidence), unanimity, the **Harman gate** (don't settle while a neighbour who can read a sector you cannot
may hold evidence on it that could overturn your answer; ask for it), and the hard gate (don't settle until every such
sector's evidence is in hand). Two fixes on the way, both on the principle used for defeat: whether evidence is
high-impact is judged on the agent's own evidence, not on echoed claims; and an ask counts as a hearing of that sector.

Team answer correct / share of budget used. Survey strength varies how misleading the shared evidence is.

| survey | isolated: one / vote / pass@15 | protocol | none | threshold | unanimity | Harman gate | hard gate |
|---|---|---|---|---|---|---|---|
| medium | 0.21 / 0.03 / 0.97 | pooled | 0.03 / 1.00 | 0.00 / 0.08 | 0.00 / 0.08 | 0.09 / 0.97 | 0.22 / 1.13 |
| | | standing | 0.03 / 1.00 | 0.01 / 0.20 | 0.02 / 0.35 | **0.62 / 0.80** | 0.71 / 1.12 |
| | | sophisticated | 0.09 / 1.00 | 0.07 / 0.74 | 0.10 / 0.99 | **0.68 / 0.99** | 0.71 / 1.12 |
| mild | 0.31 / 0.38 / 1.00 | pooled | 0.32 / 1.00 | 0.24 / 0.23 | 0.25 / 0.39 | 0.45 / 0.95 | 0.49 / 1.14 |
| | | standing | 0.32 / 1.00 | 0.27 / 0.32 | 0.33 / 0.85 | **0.75 / 0.76** | 0.76 / 1.08 |
| | | sophisticated | 0.28 / 1.00 | 0.33 / 0.87 | 0.30 / 1.00 | **0.75 / 0.95** | 0.77 / 1.11 |
(The strong survey is nearly unsolvable: the best cell is 0.38.)

What it shows (calibration only):
1. **The settling norm is what rescues a hidden profile.** Rules that settle on one's own confidence (threshold, hint,
   unanimity) settle early and wrong, often worse than not settling at all. The Harman gate lifts the team from 2–33% to
   62–75%, far above the isolated vote (3%, 38%), and it does so while using less of the budget than the hard gate.
2. **It needs claims not to be counted as votes.** Pooled teams with the Harman gate stay low (9%, 45%): they gather the
   evidence but echoed claims outvote it. Standing and the sophisticated updater both succeed, and tie again.
3. **Level 3 is not reached:** pass@15 of isolated agents stays high (0.97, 1.00), because with 15 agents some isolated agent
   lands on the Prize by chance. A smaller team, or a stricter split, would make level 3 a real test.
4. **Harman gate vs hard gate (H7):** the Harman gate comes within a few points of the hard gate's accuracy at 70% of its
   cost. The comparison under shared evidence, where the hard gate should waste budget, is next.

Still to do for stage 4: tune settling thresholds with parity; the shared-evidence and partly split arms of H7; graphs other
than complete; calibrate the survey (medium looks right); smaller teams for a meaningful level 3.

## Follow-ups (2 December 2026, evening)
**Realistic sophisticated updater (`soph_net`).** It cannot see provenance, so it discounts a partner's claim by how many of
that partner's own neighbours claimed the same sector the round before (weight 1 / (1 + k)). Tuned, fresh seeds
(`results/soph_net.csv`): it still ties standing on the team answer everywhere (complete graph, claims: 1.00 vs 1.00 medium,
0.99 vs 0.98 hard; κ = 4: 1.00 vs 0.94). Speed: median rounds to a right answer 14 (medium) and 17 (hard), against standing
26 and 24, shared inquiry 17 and 16, the idealized updater 9 and 16.

**H7 arms (`results/h7_arms.csv`).** Shared evidence: the Harman gate settles about as early and as accurately as the
confidence threshold (free data, standing: 0.95 at 38% of budget vs 0.93 at 32%). The hard gate, as operationalized for
shared evidence (settle once no disagreeing claim is unheard), settles too early and does badly (0.73–0.78). It should
instead wait for every partner's evidence; to be fixed. Split evidence: only the Harman and hard gates succeed (see below).

**Split evidence with tuning parity (`results/split_parity.csv`).** An untuned first look had standing beating the
sophisticated updater under split evidence (0.68 vs 0.60). With the settling threshold tuned for every protocol and fresh
seeds over five graph draws, that advantage disappears:

| Harman gate | random-8 (5 draws) | complete, 15 | complete, 6 |
|---|---|---|---|
| pooled | 0.01 | 0.00 | 0.07 |
| standing | 0.72 (budget 0.97) | 0.61 (0.87) | 0.59 (1.05) |
| shared inquiry | 0.67 (1.00) | 0.62 (0.89) | 0.60 (1.06) |
| sophisticated updater | 0.76 (1.08) | 0.67 (1.04) | 0.59 (1.10) |
| realistic updater | 0.72 (1.11) | 0.67 (1.07) | 0.57 (1.12) |

Isolated agents, 6-agent team: vote 0.10, pass@6 0.77. So level 3 is still not reached; level 2 is passed by a wide margin.

**Reading.** The settling norm does the work in hidden profiles, and it needs claims not to be counted as votes. Any protocol
that avoids counting echoes as votes (standing, or either updater) succeeds with it; pooled teams fail even with it. Standing
uses somewhat less budget (0.87–0.97 vs 1.04–1.11) but is no more accurate.
