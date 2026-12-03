# Norms of Inquiry in Networked Teams: Master Design and Phase 0 Results

Daniel C. Friedman. Draft for Eamon Duede, 2 December 2026. Simulator, scripts and full results: github.com/dcfriedman/shared-inquiry-sim.

## 1. Summary

**Question.** When agents inquire together, three things determine whether the group gets the right answer:
- what each member does with a teammate's claim (*uptake*);
- when a member may commit to an answer for the group (*closure*);
- how members coordinate their work (*coordination*).

We compare norms for each against the strongest alternatives from network epistemology, the social epistemology of testimony, institutional theories of science, and multi-agent AI. The comparisons hold the evidence budget fixed and grade every protocol against agents who never communicate.

**Approach.**
- **Phase 0, now complete,** is an agent-based model. It has two environments: a noisy-search task with decoys, and Zollman's two-armed bandit.
- **Phase 1, designed and costed,** runs the norms with real agent teams on three tasks: software fault localization, multi-hop claim verification, and hidden-profile decisions (HiddenBench).

**Headline findings (Phase 0).**
1. **Pooling conclusions fails.** Teams that count teammates' conclusions as evidence herd onto wrong answers whenever claims outrun their grounds. The failure grows with group size and time: 0.40 correct at 50 agents and 0.37 at 120 rounds, against 1.00 for the better protocols. It can leave a team worse off than agents who never communicate.
2. **Three fixes work, and they are different kinds of norm.** Each cures the herding on its own:
   - an *uptake* norm: either check a claim before relying on it, or count each claim once at a modest weight;
   - an *assertion* norm: assert a conclusion only once you are entitled to commit to it;
   - a *currency* change: exchange evidence together with what bears on its significance, rather than bare conclusions.

   Once assertion and closure are governed, the uptake rule hardly matters: even plain pooling does as well as any other uptake rule.
3. **The closure norm is the most important single ingredient when evidence is distributed.** The norm: do not commit for the group while partners may hold evidence that could overturn your answer, and consult them. Without it, every protocol does no better than isolated agents on hidden-profile problems (members right 0.07–0.24). With it, members are right 0.49–0.64 of the time.
   - The accuracy-maximizing way to apply it is to consult nearly everyone. Gating consultation by track record never helps, even with unreliable partners.
4. **Coordination (plan sharing) has two demonstrated effects.** It makes teams faster, and it supplies the knowledge of who holds what that the closure norm needs when that knowledge is not given. It also amplifies whatever quality hearings have, good or bad.
5. **The strongest rival is an individualist.** It counts each claim once at a modest fixed weight and lets the group vote corroborate. It ties or beats "check before relying" uptake everywhere, including in two corroboration tests designed to favour checking, the second fixed in advance. It fails only when it lacks the closure norm, or must model a network it cannot see.

**Bottom line.** The model strongly supports two claims:
- norms governing *closure* and *assertion* matter epistemically;
- they should be interpersonal: consult partners, and do not broadcast conclusions you have not earned.

It supports "checking teammates' claims" as an uptake norm only against social and institutional alternatives, not against calibrated individual uptake. Phase 1 tests whether real agents can do calibrated uptake at all, which is where the uptake question will be decided.

## 2. Why this matters beyond our framework

- **Network epistemology.** Zollman's finding that less communication can be better is fragile: Rosenstock, Bruner and O'Connor showed it fails across much of parameter space. Our results relocate the problem. Herding is not a matter of how many links there are but of what flows along them and how it is used: the assertion norm, the uptake rule, and the currency.
- **Testimony and disagreement.** Two long-standing questions get quantitative answers: whether agreement should be discounted for non-independence (Goldman), and whether consultation should track reliability (reliabilism). Inclusive consultation does at least as well as track-record gating, and count-once uptake is the strongest uptake rule.
- **Norms of assertion.** A commitment norm on assertion, of the kind familiar from the knowledge-norm literature, dissolves information cascades for any uptake rule. This links speech-act normativity to collective accuracy.
- **Hidden profiles.** The classic group-decision failure (Stasser and Titus) is cured by a closure norm, not by more communication.
- **Multi-agent AI.** Agent teams increasingly debate, vote and verify. Our results suggest designers should govern when agents commit and what they assert, and that "verify teammates" matters less than these.
- **Interpersonalism.** The closure norm defended in "Cooperation and Shared Inquiry" (AJP) derives from cooperative ties: Directed Openness puts co-inquirers' possible evidence on one's epistemic hook. The model is the first evidence that complying with it pays.

## 3. Framework in general terms

| component | norms compared | general literature |
|---|---|---|
| uptake | pool conclusions; weight by track record; earned hearings; check before relying (standing); count once at a modest weight; random hearings | Zollman; Goldman; reliabilism; advice-taking |
| closure | confidence threshold; unanimity; consult before committing (settling norm, via Harman 1986 and Friedman, AJP); wait for all evidence (hard gate) | Harman; hidden profiles; collective stopping |
| assertion | estimates only; conclusions freely; conclusions once confident; conclusions once committed | norms of assertion; cascades |
| coordination | none; announce-then-adjust plans with a cost (Mutual Responsiveness); division of work; central scheduler | Bratman; Kitcher and Strevens on division of labour |
| currency | conclusions; raw data; data with significance flags | "Redeeming Scientific Deliberation" |

**Rivals.**
- *Individualist:* Thompson sampling; ε-greedy; an idealized count-once updater; a realistic updater that infers echoes from a network map.
- *Institutional:* credit incentive; central scheduler; assigned review; the full institution.
- All rivals are tuned by the same grid search, on calibration seeds, then tested on fresh seeds.

**The equal-budget ladder** (He, Cai et al. 2026). Every protocol is graded against:
- one agent;
- the majority vote of isolated agents at the same budget;
- under distributed evidence, the best isolated agent at the same budget.

## 4. The model

**Environment.** Nine options; one is the prize (rate 0.5), two are decoys (0.4 at the medium level, 0.45 at the hard level), and six are water. Each round, an agent sweeps one option with n pings and updates a Beta-Binomial belief. There are 15 agents on six graphs, from the cycle to the complete graph, over 60 rounds.
- *Distributed-evidence variant:* each agent can observe only a third of the options, and a misleading common survey favours a decoy (a hidden profile).
- *Second environment:* Zollman's two-armed bandit.

**Communication.**
- *Free data:* everyone sees all results.
- *Claims:* each agent announces its lead and a coarse confidence. A heard claim enters belief either as pseudo-evidence for the claimed option (a conclusion, weight κ) or as the speaker's estimate.
- *Bounded attention:* one claim heard per round.

**Outcomes.**
- *Primary:* team answer correct (plurality of members).
- *Secondary:* member accuracy; time to a lasting right answer; regret; budget; share of rounds acting on the true answer; lock-in.

**Where the parameters come from.**

| parameter | source |
|---|---|
| Beta-Bernoulli agents, bandit, graphs | literature (Bala and Goyal; Zollman) |
| gap, pings, team size, horizon | literature range (Rosenstock et al.); swept |
| hidden profile with misleading survey | Stasser and Titus paradigm |
| claim weight κ | ours; anchored to advice-taking data (people move about 30% toward advice → κ ≈ 1–5); swept 0.5–64 |
| claim decay δ = 0.9 | ours (persuasion bias, DeMarzo et al.); robustness: none, full, current-only |
| hearing count, verified bonus, thresholds | tuned per protocol under parity |
| coordination cost γ = 0.1, ask cost 0.2 | ours; γ mapped 0–0.5; ask cost swept |

## 5. Results

### 5.1 The problem: pooling conclusions herds

- **Zollman replicates in both environments.** In the bandit, the cycle beats the complete graph.
- **Claim sharing produces permanent decoy lock-in that rises with density.** At the medium level, κ = 2, it goes from 0% on the cycle to 36% on the complete graph.
- **Dense pooling can fall below isolated agents:** 0.51 vs 0.92 at κ = 4.
- **The failure grows with team size and horizon.** At 50 agents, pooling scores 0.40 on the complete graph; at 120 rounds, 0.37.

### 5.2 Uptake norms

Complete graph, claims, medium level, tuned protocols (team correct):

| protocol | team correct |
|---|---|
| pooled | 0.70 |
| reputation-weighted | 0.73 |
| earned hearings | 0.72 |
| random hearings | 0.85 |
| best institution | 0.72 |
| standing (check) | 1.00 |
| shared inquiry | 0.99 |
| count-once updater | 1.00 |

- **Retuned at every κ from 1 to 32,** standing and shared inquiry hold at 0.96–1.00 and the updater at 0.99–1.00, while pooling falls to 0.30.
- **The updater's secret is calibration.** Tuned, it holds the effective weight of a claim at about 0.2–0.4, close to human advice-taking, and counts agreement once.
- **Two corroboration tests failed.** Both were designed so that independent agreement would matter: the first with thin evidence; the second, fixed in advance, with bursty decoys, member-level accuracy and no final vote. The updater led by 0–13 and 6–12 points respectively.
- **Mixed speakers (overclaimers and calibrated):** one modest count-once weight copes as well as checking.
- **Speed:** the updater is never slower. Standing slows under strong testimony (22 rounds at κ = 32).
- **Where checking beats the updater:** when the updater must infer echoes from a network map it only partly knows (a quarter of the links: 0.64 vs 0.99).

### 5.3 Closure norms

**The settling norm is necessary under distributed evidence.**

| uptake | threshold closure | settling norm |
|---|---|---|
| count-once | 0.07 team / 0.22 members | 0.63–0.76 / 0.57–0.62 |
| standing | 0.00–0.01 / 0.09–0.14 | 0.54–0.71 / 0.50–0.54 |
| shared inquiry | 0.00–0.01 / 0.10–0.14 | 0.57–0.70 / 0.49–0.53 |
| pooled | 0.00 / 0.00 | 0.00–0.01 / 0.00–0.02 |

- **Consultation scope.** Inclusive consultation ≥ track-record gating, in every cell and with or without unreliable partners. Tuning a value-of-information policy for accuracy converges to near-inclusive consultation (consult wherever there is a 2–5% chance of being overturned). Tuning it for efficiency costs 6–20 points.
- **Shared evidence.** The settling norm is nearly idle. Waiting for everyone's evidence (the hard gate) costs about twice the budget for little gain.
- **Testimony as agenda-setting** (a claim blocks commitment until tested) adds nothing beyond the settling norm.

### 5.4 Assertion norms

Shared evidence, complete graph, κ = 8, medium (team correct):

| uptake | estimates only | conclusions freely | conclusions once confident | conclusions once committed |
|---|---|---|---|---|
| pooled | 0.99 | 0.40 | 0.95 | 0.97 |
| standing | 1.00 | 0.61 | 0.99 | 1.00 |
| count-once | 1.00 | 0.98 (slow) | 0.99 | 0.99 |

Gating assertion removes cascades for every uptake rule, including plain pooling.

**Distributed evidence.**
- Free assertion is catastrophic for pooled uptake (members 0.00) and costs every other rule 3–15 points.
- With gated assertion plus the settling norm, pooled uptake does as well as any rule (members 0.61–0.69).
- Commitment-gating does not beat confidence-gating even here (within ±0.04). Any entitlement gate on asserting conclusions works.

### 5.5 Coordination (Mutual Responsiveness)

- **Speed.** At γ ≤ 0.1, shared inquiry matches standing's accuracy and is faster (verdict sharing cuts 22 rounds to 16). At short horizons it beats standing (0.82 vs 0.60 at 20 rounds).
- **Coverage knowledge.** When agents are not told who holds what, plan sharing lets them satisfy the settling norm: members 0.44, at 0.59 budget. Without it, agents score 0.14–0.23 unless they infer from silence (0.34–0.48, at a higher cost per member).
- **An amplifier.** With rubber-stamp hearings (marked done, no real check), standing degrades gracefully. Shared inquiry degrades faster, because shared verdicts spread the fake hearings: 0.69 when only a quarter check.
- **Costs.** Accuracy holds to a coordination cost of about 0.25. Dividing sectors pays under free data. Plan sharing costs accuracy when the gap between options is small.

### 5.6 Currency

When instrument errors are systematic, exchanging raw results converges on the error as surely as exchanging conclusions does (lock-in 72–98% on dense graphs). Adding a flag about the instrument lifts correct consensus from 0–0.2 to 0.4–0.97, and reverses the density penalty: denser networks then do better.

### 5.7 Robustness and corrections

- **Decisive modelling choices:**
  - how a claim enters belief (as a conclusion or as an estimate);
  - that a checked claim is replaced by one's own check;
  - that claims decay.

  All three are disclosed and mapped (see the defences document).
- **Robust across the Rosenstock-style sweep:** gap, pings, team size (6–50) and horizon (20–120). Hearings far above pooling, and the updater at least matching hearings.
- **Corrections made along the way, all reported:**
  - "standing fails at high κ" was a tuning artifact;
  - the first hard-gate version was a hidden data channel;
  - the first E10 used random error, which cannot test reason-giving;
  - hearing protocols that failed at κ = 8 with settling recover to 0.93–0.96 when retuned.
- **Phase 0 is exploratory.** Several choices followed exploratory runs; the corroboration v2 test was fixed in advance.

## 6. What the results support, and how strongly

| claim | support | confidence |
|---|---|---|
| Pooling conclusions causes herding that grows with density, size and time | strong, robust across everything tried | high |
| Hearings (and count-once uptake) beat pooling, reputation and institutions | strong, both environments, tuned rivals | high (in the model) |
| A closure norm requiring consultation is necessary when evidence is distributed | strong, every uptake rule, every graph | high (in the model) |
| Consultation should be inclusive rather than reliability-gated | consistent but modest (0–5 points) | moderate |
| Assertion norms dissolve cascades | strong, every uptake rule, shared and distributed evidence | high (in the model) |
| Asserting only once committed beats asserting once confident | not supported (equal) | low |
| Plan sharing supplies what the closure norm needs | one design, clear effect | moderate |
| Checking teammates beats calibrated individual uptake | not supported; two tests failed | low; withdrawn |
| These transfer to real agents | untested | open; Phase 1 |

**The main external-validity question** is whether real inquirers (LLM agents, people) assert conclusions beyond their grounds and take them up strongly. Advice-taking data put human uptake weight where that matters only if claims are read as conclusions. Phase 1 measures it.

## 7. Phase 1: agent teams

**Tasks.**
1. Defects4J fault localization with injected honest or deceptive flakiness.
2. Multi-hop claim verification (HoVer or FEVER) with misleading documents.
3. HiddenBench (65 hidden-profile tasks), which puts us on RCI's equal-budget ladder.

**Agents.** Version A: Jev decides over evidence that a small LLM extracts once per item, plus an LLM confirmation tier. Version B: LLM agents throughout.

**Conditions.**
- Verification rule (none, random, track-record-gated, automatic) × plan sharing, in two architectures.
- Orchestrator; self-written protocol; RCI's fact forwarding and gated blackboard; challenger and trust-weighted defences.
- Proposed from Phase 0: a code-level count-once aggregator.

**Confirmatory hypotheses** (Holm-corrected):
- *D1:* automatic verification with plan sharing beats vote.
- *D2:* plan sharing does not raise cost per correct answer.
- *D3:* automatic beats track-record-gated verification.
- *D8:* peers are not inferior to an orchestrator (5-point margin).
- *D13:* the settling norm is non-inferior to the hard gate on HiddenBench and to the threshold on Task 1.

**Phase 0 suggests adding:**
- *Uptake measurement before any test.* How far a teammate's claim moves an agent beyond what its evidence warrants. This locates agents in or out of the herding regime and fixes in advance how a null on D1 is read.
- *Hearing quality.* Whether a hearing changes the hearer's belief.
- *Assertion norms as a manipulated factor.* Conclusions freely, once confident, or once committed.
- *Member-level accuracy and team-level accuracy,* reported separately.

**Power.** At half the simulated effects, D1 and D3 need about 360 paired episodes. D8 needs about 1,900 paired episodes from a larger pool of faults; at October's Jev price, the extra cost of keeping its 5-point margin is about $135.

**Cost.** Version A comes to about $2.4–3.4k.

## 8. Open questions for discussion

1. **Framing.** One paper or two? Option (a): a philosophy-of-science paper on closure and assertion norms, with uptake as a secondary result. Option (b): an AI paper on the agent experiments.
2. **Phase 1 centrepiece.** Is the closure-norm result strong enough to make HiddenBench, D13 and a consultation-scope factor the centrepiece of Phase 1?
3. **The count-once aggregator.** Should it be a confirmatory rival in Phase 1? Phase 0 predicts it ties.
4. **Assertion norms.** Do they deserve their own Phase 1 block? They are cheap to manipulate in prompts.
5. **Venues.** Philosophy of Science or BJPS for Paper 1; AAMAS or an agents track for Paper 2.
6. **Collaborators.** Whether Ian Foster and Gus are still involved, and in what role.

## 9. Materials

The repository contains:
- the simulator (`siq/`), with tests;
- every script and result (`scripts/`, `results/`);
- the stage-by-stage result notes;
- `DEFENSES.md` (the modelling choices and their weak points);
- `PHASE1_PREREG_DRAFT.md`;
- design documents v1.3–v2.2.
