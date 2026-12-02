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

Next: settle action with a cost of delay; settling rules (threshold, hint, Harman gate, unanimity, hard gate); outcomes
(correct answers per budget, ladder level 3, premature and late settling).
