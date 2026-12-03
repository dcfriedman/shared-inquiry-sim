# Corroboration test: does the blunt "count agreement once" rule fail when evidence is thin?

Prediction (from the map test): the idealized updater counts a sector once however many partners claim it, which throws
away genuine corroboration. That should cost it where each agent's own evidence is thin, so agreement among partners is real
information: few pings per sweep, a short horizon, a larger team.

Design: claim sharing, medium gap, κ = 2, decay 0.9; six conditions; every protocol re-tuned per condition on calibration
seeds by the same grid search; fresh seeds; random-8 (5 draws) and the complete graph. Data:
`results/corroboration_part1.csv`, `results/corroboration_part2.csv`.

## Team answer correct, complete graph (random-8 in brackets)
| condition | isolated vote | pooled | standing | shared inquiry | idealized updater | realistic updater |
|---|---|---|---|---|---|---|
| 10 rounds, 1 ping | 0.45 | 0.27 (0.36) | 0.38 (0.49) | 0.41 (0.44) | 0.45 (0.48) | 0.47 (0.53) |
| 10 rounds, 5 pings | 0.73 | 0.56 (0.72) | 0.70 (0.79) | 0.66 (0.73) | 0.81 (0.81) | 0.77 (0.80) |
| 20 rounds, 1 ping | 0.59 | 0.27 (0.38) | 0.59 (0.67) | 0.55 (0.58) | 0.66 (0.71) | 0.66 (0.62) |
| 20 rounds, 2 pings | 0.70 | 0.36 (0.50) | 0.76 (0.81) | 0.66 (0.70) | 0.80 (0.84) | 0.72 (0.77) |
| 60 rounds, 1 ping | 0.74 | 0.31 (0.47) | 0.81 (0.85) | 0.79 (0.82) | 0.88 (0.88) | 0.90 (0.89) |
| 20 rounds, 1 ping, 30 agents | 0.68 | 0.27 (0.48) | 0.66 (0.74) | 0.66 (0.68) | 0.79 (0.78) | 0.73 (0.75) |

## What it shows
1. **The prediction fails.** With thin evidence, the idealized updater does as well as or better than standing in every
   condition (by 0 to 13 points), and so does the realistic updater in most.
2. **Why it doesn't suffer.** Tuned for thin evidence, it uses claims very lightly (weight 0.25), so agents' judgments stay
   nearly independent, and the team's final plurality then does the corroborating. Throwing away agreement during inquiry
   costs nothing when agreement is counted at the end. The strongest individualist strategy here is the wisdom-of-crowds
   one: keep judgments independent, use testimony lightly, aggregate at the end.
3. **Thin evidence is hard for every interactive protocol.** With very little evidence (10 rounds, 1 ping), nothing clearly
   beats the isolated vote, and pooling is far below it. Standing pays for its hearings in scarce sweeps.
4. Shared inquiry (with MR) does no better than standing here; shared verdicts trade accuracy for speed when evidence is thin.

## Implication
Against vote-counting, reputation and institutions, shared inquiry's advantage is robust. Against a well-designed
individualist that keeps judgments independent and lets the final vote corroborate, the model shows no advantage, and under
thin evidence a small disadvantage. Where the individualist needs a model of the network (the map test), shared inquiry wins.
The paper's claim should be pitched accordingly: shared inquiry is a norm finite agents can follow that reaches what
sophisticated testimony-handling reaches, without its informational demands, and it beats the social alternatives; the model
does not show it beats the best individualist strategy. Settings where the team cannot aggregate at the end (each member
must act on their own belief), or goods the model does not score, are where a further advantage would have to be found.

# Stubborn-teammate test
One to three agents always claim the same Decoy at high confidence, whatever they find; team answer over honest agents only.
Tuned stage 5 parameters, fresh seeds. Data: `results/stubborn_test.csv`. Complete graph, team answer correct:

| stubborn agents | pooled | reputation | standing | shared inquiry | idealized updater | realistic updater |
|---|---|---|---|---|---|---|
| 0, medium | 0.72 | 0.74 | 1.00 | 0.99 | 1.00 | 0.99 |
| 3, medium | 0.62 | 0.60 | 1.00 | 0.95 | 1.00 | 0.99 |
| 0, hard | 0.76 | 0.70 | 0.97 | 0.94 | 0.99 | 0.98 |
| 3, hard | 0.64 | 0.66 | 0.94 | 0.86 | 0.96 | 0.95 |

Standing and both updaters shrug off stubborn teammates; pooling and reputation weighting do not (reputation can't help,
because a partner's record measures agreement with one's own lead, which the stubborn chorus inflates). Shared inquiry loses
some ground at the hard level (0.86), plausibly because shared verdicts let a captured partner's "hearing" stand in for one's
own. The updater survives because, tuned, it uses claims lightly.

# Version 2 (preregistered in CORROBORATION_V2_PREREG.md before running): the prediction fails again
Bursty mimic Decoys, thin evidence, **member accuracy** (share of agents whose own final lead is the Prize), every protocol
retuned on member accuracy. Averages over random-8 and the complete graph:

| condition | isolated agent | pooled | standing | shared inquiry | idealized updater | realistic updater |
|---|---|---|---|---|---|---|
| 20 rounds, 1 ping | 0.31 | 0.34 | 0.37 | 0.34 | **0.46** | 0.40 |
| 20 rounds, 2 pings | 0.42 | 0.41 | 0.47 | 0.45 | **0.53** | 0.51 |
| 60 rounds, 1 ping | 0.45 | 0.40 | 0.54 | 0.51 | **0.65** | 0.60 |
| 20 rounds, 1 ping, 30 agents | 0.30 | 0.37 | 0.39 | 0.34 | **0.45** | 0.43 |

**Verdict under the fixed rule: fails.** The better of standing and shared inquiry trails the idealized updater by 6–12 points
in all four conditions, and trails the realistic updater by 3–6. Per the stopping rule there is no version 3.

**What it shows.** Removing the final vote does not help standing; it hurts it. On team accuracy (secondary), standing teams
do much better than their members (e.g. 0.82 team vs 0.53 members, 60 rounds), because hearings leave members on diverse leads
that a vote corrects. When each member must act on its own belief, discounting echoes while using testimony lightly beats
checking. Under thin evidence, checking spends scarce sweeps on other agents' claims, and the corroboration it gathers is
worth less than the sweeps it costs.

**Implication.** The individualist challenge is now robust across two designs. The paper should not claim that shared inquiry
beats the best individualist strategy. Its defensible claims are:
- it beats the social and institutional alternatives;
- it approaches the ideal without the network knowledge the ideal needs (map test);
- its value lies in team-level outcomes (the team answer), not in making each member individually more accurate.

The third claim fits the interpersonalist view that shared inquiry is a property of the group's inquiry, but it is also a
concession that should be stated plainly.
