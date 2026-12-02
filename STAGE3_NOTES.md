# Stage 3 (in progress): hearings and Mutual Responsiveness — what the first runs show, and a decision needed

Status: the protocols are built and tested (`siq/inquiry.py`, `tests/test_stage3.py`). The calibration grid has **not** been
run, because the first runs exposed a modelling choice that decides H2, H4 and H6, and it should be made on principle,
before results, not by picking the version that favors standing. All numbers below: medium level (ε = 0.1, n = 5), 60 rounds,
1,000 runs, claim sharing. References: isolated agents' majority vote 0.92, isolated agent alone 0.58.

## 1. Standing as literally specified does worse than pooling
"Team" = team answer correct; "lock" = Decoy lock-in.

| complete graph, κ = 2 | team | lock |
|---|---|---|
| pooled | 0.67 | 0.32 |
| standing (v1.5 §4 as written) | 0.26 | 0.35 |
| standing + MR | 0.27 | 0.38 |

Diagnosis (traced round by round):
1. **Echoes manufacture "decisive" evidence.** Re-counting every partner's claim every round (stage 2's rule) piles up
   pseudo-contacts, so the majority's lead looks decisive and its agents dismiss minority claims unheard (early defeat),
   while minority agents must spend sweeps hearing the majority. Judging defeat on own data only (now the default,
   `defeat_on="data"`) removes this but doesn't fix the result.
2. **Hearings starve agents of tests of their own lead.** Under the literal rule (unheard claims take priority every
   round), wrong leads propped up only by echoes never get swept and knocked down: by round 60 about a third of agents
   lead a Water sector. Fewer hearings mean less harm, monotonically (every 2nd round 0.40; every 4th 0.50; only
   high-confidence claims 0.66).
3. **A hearing is swamped by the claims still counted in the hearer's beliefs.** Two sweeps of a minority's Prize claim
   can't outweigh dozens of echoed Decoy pseudo-contacts.

## 2. Two modelling choices decide the result
**(a) How claims enter belief.** `claim_mode="accumulate"` (stage 2): every claim adds pseudo-contacts every round, without
bound. `claim_mode="current"`: belief = own data + partners' *current* claims, so a partner's influence is replaced when
they update, not summed forever. Cascades still occur under "current" (your claim shapes my lead, which I pass back), but
only at higher κ (complete graph, κ = 4: lock-in 0.18).

**(b) What a claim does once heard.** Either it keeps counting as evidence (`heard_replaces=False`, the literal reading:
standing "weight: equal"), or the agent's own check replaces it (`heard_replaces=True`: having scrutinized the claim
itself, the agent relies on its own evidence; this covers agreeing claims too, since standing is owed to every partner).

| | random 8 | complete |
|---|---|---|
| **accumulate, κ = 2** | | |
| pooled | 0.85 (0.13) | 0.67 (0.32) |
| standing, heard claims keep counting | 0.52 (0.40) | 0.26 (0.35) |
| standing, own check replaces claim | 0.86 (0.00) | 0.66 (0.00) |
| earned, own check replaces claim | 0.80 (0.16) | 0.52 (0.44) |
| random hearing, own check replaces claim | 0.84 (0.07) | 0.57 (0.23) |
| **current, κ = 4** | | |
| pooled | 0.92 (0.03) | 0.61 (0.18) |
| standing, heard claims keep counting | 0.92 (0.04) | 0.59 (0.29) |
| standing, own check replaces claim | **0.99 (0.00)** | **0.99 (0.00)** |
| earned, own check replaces claim | 0.98 (0.00) | 0.70 (0.17) |
| random hearing, own check replaces claim | 1.00 (0.00) | 0.94 (0.01) |

Cells: team answer correct (Decoy lock-in).

Under "current" claims with checks replacing claims, standing removes lock-in on the dense graph and beats both pooling and
earned hearing; random hearing at matched volume comes close, and earned hearing does worst (the H4 pattern). Individual
agents stay more diverse (share leading the Prize 0.73) while the team answer is right, which is transient diversity at work.

## 3. Why this must be decided on principle, now
These are exploratory calibration runs. If we choose the variant because it makes standing win, Paper 1's confirmatory tests
are compromised (a garden of forking paths). The choice should be argued from the account and fixed in the preregistration,
with the other variants reported as robustness checks.

Arguments for each reading of (b):
- *Own check replaces claim:* Directed Openness gives a partner's claim standing to be **heard**, i.e. scrutinized, and
  "calls for no deference" (v1.5 §4). Continuing to count a claim as evidence after checking it oneself is a form of
  uptake, not scrutiny. This matches the executive summary's contrast: count it, weigh it, or **check** it.
- *Heard claims keep counting:* the level table says standing gives claims "equal" weight, like pooling; on this reading
  standing adds hearings to pooling rather than replacing counting. It is the literal text, and it makes standing harder
  to vindicate.

Note: under "own check replaces claim", standing is close to the sophisticated-updater rival (H3), which discounts
echoed claims by inference rather than by checking. H3 then becomes the decisive test of whether checking adds anything
over better inference.

Arguments for (a): "current" is the more natural model of testimony (a partner's view counts once, and is replaced when it
changes); "accumulate" is the DeMarzo-style persuasion bias the design cited for cascades, but without decay it lets
testimony grow without bound relative to data. A middle option is accumulation with decay.

## 4. Other changes made in stage 3 (defaults)
- Defeat is judged on the agent's own data (`defeat_on="data"`): echoes of others' claims can't count as decisive evidence
  against a claim. This follows "defeated only by meaningful epistemic considerations".
- Mutual Responsiveness moves only hearing sweeps (`mr_scope="hearings"`), to another uncrowded unheard claim or the
  agent's own lead, never to an arbitrary sector. (Letting MR move any sweep spread agents across 8 sectors a round, most
  of them Water.) So MR alone (pooled + MR) does nothing but pay γ, as the design's mechanism implies.
- Hearing priority is literal by default (`hear_every=1`); `hear_every` and `hear_min_conf` are kept as parameters.

## Decision needed (Dan, Eamon)
1. What a heard claim does: keeps counting, or is replaced by the agent's own check.
2. How claims enter belief: accumulate, current, or accumulate with decay.
3. Whether hearing priority should be literal (every round) or interleaved with tests of one's own lead.
