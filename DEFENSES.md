# Defending the modelling choices

Shared-inquiry simulator, Phase 0. Draft of 2 December 2026.

## 0. The burden, stated honestly

A referee's sharpest objection will not be about any single choice. It will be about provenance. Under the literal v1.2 specification, standing did worse than pooling. Several of the choices below were made after diagnosing why. That is a garden of forking paths, and denying it would be a mistake. The defence has four parts.

1. **Mechanism, not outcome.** Each change answered a diagnosed mechanism: echo-inflated beliefs, hearings starving the agent's own inquiry, circular defeat checks. None was chosen by searching for the value that made standing win. Each one also makes the model a better rendering of the norm it claims to model (sections 2–7).
2. **Parity.** Every change applies to every level it could apply to: reputation, earned and random hearings all get the same replacement rule and decay. Every rival was retuned afterwards on calibration seeds and tested on fresh seeds.
3. **Disclosure.** The two choices the advantage depends on (replacement and decay) are reported together with what happens without them (section 1 of `REMAINING_SIMS_RESULTS.md`).
4. **Preregistration from here on.** The LLM phase runs on the v1.8 design as fixed. Phase 0 is exploratory and should be labelled that way in the paper.

Each section below gives the choice, its grounds, when it was adopted, what the evidence says about sensitivity, the weak point, and the reply.

## 1. Claims enter belief as pseudo-contacts

**Choice.** A heard claim "my lead is the Prize" adds κ·confidence pseudo-contacts to the claimed sector.

**Grounds.** The phenomenon being modelled is the claim cascade of the Zollman literature: conclusions are passed along and treated as evidence for themselves. A claim of the form "C is the one" asserts a conclusion. A receiver who takes it at face value counts it as evidence that C is the best sector, and in this environment that is what contacts are.

**Adopted.** In the original specification, before any results.

**Evidence (new, this round).** Two weaker readings were tested:

- With **pseudo-pings at the Prize rate**, there is no cascade problem at any κ from 2 to 64.
- With **the claimer's own estimate**, there is no cascade problem up to κ = 16. A modest one appears at κ = 64: pooling falls to 0.78 on the complete graph. In that regime the ordering replicates (standing 0.94, SI 0.98, updater 0.98).

**Weak point.** This is the most important vulnerability in the whole kit. Cascades need testimony whose conclusions outrun their grounds. If agents reported calibrated estimates, there would be little for any norm to rescue.

**Reply.** The thesis has to be stated conditionally: where exchange carries conclusions that outrun their grounds, standing and shared inquiry defuse the resulting cascades, and pooling does not. This is the regime Zollman-style models assume. Whether real agents are in it is an empirical question, not a modelling one. It is the right question for Phase 1. LLM agents exchange verbal conclusions, and whether they overweight peers' assertions can be measured directly. That makes the LLM phase a test of the antecedent, not a decoration.

## 2. After a hearing, the agent's own check replaces the claim (with a bonus ω for concurrence)

**Choice.** Once an agent has tested a partner's claimed sector itself, the claim stops adding pseudo-contacts. If the check agrees with the claim, the claim keeps a small residual weight ω.

**Grounds.**

- *Standing as scrutiny.* Standing, on the interpersonalist account, is being owed a hearing. A hearing is scrutiny, not deference. A "hearing" after which the testimony counts at full weight regardless of what the hearing found is not a hearing.
- *Screening off.* Once you have checked the instrument yourself, the testimony's bearing on that sector is mostly screened off by your own evidence.
- *Corroboration.* What the testimony still adds is independent corroboration: two inquirers converged. That is what ω represents ("good that we verified").

**Parity.** The rule applies to every level that gives hearings (reputation, earned, random, standing), not only to standing.

**Adopted.** After exploratory runs, where heard claims kept counting and standing was indistinguishable from pooling.

**Evidence.** Without replacement, standing scores 0.70 and 0.66 (pooling 0.70 and 0.69). The results are insensitive to ω: 0 and 1 give 0.97–0.98.

**Weak point.** "So standing's advantage is just: check before you believe. An individualist can do that." Correct, and the idealized updater does it well.

**Reply.** Concede the point and sharpen the claim. What standing contributes is not checking as such but an allocation of checking: whose claims are owed scrutiny, under bounded attention. The finding is that standing works exactly insofar as it turns uptake into checking. That is a substantive result about what the norm is for, and it fits the "Why Share Inquiry?" picture of openness as directed rather than general.

## 3. Claims accumulate, with decay δ

**Choice.** Pseudo-evidence from claims accumulates across rounds and decays by δ = 0.9 per round.

**Grounds.** There are two extremes, and both are bad models:

- **No decay:** the same repeated claim is counted afresh every round, so pseudo-evidence grows without bound. This is persuasion bias in the sense of DeMarzo, Vayanos and Zwiebel (2003), taken to its limit.
- **Current claims only:** agents have no memory of testimony at all.

Decay is the intermediate case. δ was calibrated on pooled runs only, with one target: that a cascade problem exists on dense graphs and not on the cycle. It was never tuned on standing.

**Adopted.** After exploratory runs, as one of Dan's decisions.

**Evidence.**

- *No decay:* standing collapses (0.65 and 0.55). Shared inquiry with MR holds at 0.90–0.92.
- *Current claims only:* cascades mostly vanish (pooling 0.96–0.98), so there is little to rescue.

**Weak point.** The advantage of standing alone depends on δ.

**Reply.** The no-decay result is itself informative. It is where Mutual Responsiveness earns its keep: when echoes are unbounded, standing alone fails and the full structure survives. That supports the claim that the two pressures do different work, which is better for the thesis than standing doing everything.

## 4. Defeat is judged on the agent's own data

**Choice.** Whether a heard claim is defeated is decided on the agent's own sweeps, not on its full beliefs.

**Grounds.** A defeater has to be independent of what it defeats. Full beliefs already include the echoes of the claim, so judging defeat on them is circular.

**Adopted.** After diagnosing early defeat failures.

**Evidence.** Changing it makes no difference (standing 0.98 either way).

**Weak point.** None of substance.

## 5. Hearings alternate with tests of the agent's own lead

**Choice.** An agent gives a hearing every second round and tests its own lead in between.

**Grounds.** On the interpersonalist account, openness is directed: hearings are owed, not unlimited. An inquirer whose every action is spent on others' claims has stopped inquiring. Bounded agents have agendas of their own.

**Adopted.** After diagnosing that, under absolute priority for hearings, agents never tested their own leads.

**Evidence.** Robust. With hearings given priority every round, the results are 1.00 and 0.96 (vs 1.00 and 0.98).

## 6. Scope of Mutual Responsiveness

**Choice.** MR coordinates hearing sweeps only, not all sweeps. Under free data sharing, it also divides the plausible sectors among the agents.

**Grounds.** Mutual Responsiveness, in Bratman's sense, is the meshing of subplans in a joint activity. The joint activity here is the hearing: the scrutiny of a claim made to the group. Exploring one's own lead is an individual plan. Division of labour only makes sense when results are pooled. Without free data, dividing sectors leaves each agent ignorant of the others' sectors.

**Adopted.** After a failure. MR over all sweeps scattered agents onto empty sectors. The data-only division was Dan's decision.

**Weak point.** This is the choice most exposed to the forking-paths charge.

**Reply.** The rejected version was not a fair rendering of MR. Coordinating every action means no individual plans at all, and Bratman explicitly leaves room for individual plans within shared agency. The scope restriction follows from the theory, even though the failure is what prompted it.

## 7. Verdicts of hearings are shared

**Choice.** Under MR, the result of a hearing is announced to partners, at weight ρ = 0.5.

**Grounds.** Responsiveness to partners' results within the joint activity is part of what makes the hearing joint. The discount stops shared verdicts from becoming a new echo channel. It plays the same role as the updater's rule of counting each sector once.

## 8. The primary outcome is the team answer

**Choice.** The headline measure is whether the team's final answer is correct. Time to answer and regret are secondary, and anything much slower is flagged.

**Grounds.** The norms are being evaluated as modes of epistemic interaction in collective inquiry, and the aim of such inquiry is a correct collective answer. Regret is a bandit notion: it measures payoff along the way, which is the right quantity for an individual gambler and the wrong one for science.

**Adopted.** v1.8, after results were in.

**Mitigation.** All three measures are reported. Standing alone is markedly slower under claims (20–26 rounds vs 10–16), and the paper says so. Shared inquiry is 14–16.

## 9. Parity and strength of the rivals

**Choice.** Every protocol is tuned on calibration seeds under the same budget and then tested on fresh seeds. The rivals include an idealized updater that discounts non-independent testimony, counting each sector once at its highest confidence.

**Grounds.** A norm should be tested against the strongest available alternative, not a straw man.

- The idealized updater is given more than a realistic agent could have: full knowledge of who heard what from whom. So the fact that H3 fails against it is a ceiling result.
- The realistic updater (soph_net) infers dependence from its own map of the network. It degrades as the map becomes partial: 0.86 with half the map and 0.64 with a quarter, against standing's 0.99.

**Reply to "the updater wins".** That is the ecological-rationality argument. Standing does nearly as well as the ideal while asking for no knowledge of the network's structure. Its advantage over the realistic updater grows exactly where such knowledge is scarce. That is a reason why social norms, rather than individual sophistication, could be the solution that inquiry under pressure arrives at.

**Disclosed losses.**

- In the corroboration test, the updater ties or beats standing. The prediction failed.
- In the harder bandit settings, the updater beats standing.

## 10. Settling, split evidence and the Harman gate

**Choice.** The settling rules are threshold, hint, unanimity, the Harman gate and the hard gate. The Harman gate refuses to settle while there is evidence one lacks that could overturn the answer, and asks for it instead. Whether evidence could overturn the answer is judged on the agent's own data with a two-standard-deviation upper bound. Claims are not counted as votes.

**Grounds.**

- *Harman.* This is Harman's (1973) point that knowledge is undermined by evidence one does not possess but could easily obtain, turned into a rule for evidence-seeking.
- *Own data.* Judging possible impact on one's own data keeps echoes out of the judgement.
- *Conservatism.* The upper bound is deliberately conservative: it errs towards asking.

**Adopted.** Partly after failures. Everyone settled at round 0 until the gate was made to anticipate partners' evidence. High-impact sectors were misjudged until impact was judged on own data.

**Evidence.** In hidden-profile cases the gate rescues 60–75% of runs, against 0–10% for the other rules. It also works for the updaters, so it is a settling norm, not a standing-specific effect.

**Open item.** The hard gate is mis-specified under shared evidence: it waits for every partner's evidence even when that evidence is redundant. This must be fixed before the comparison between the hard gate and the Harman gate (H7) is reported.

## 11. E10: why the fair version uses systematic error

**Choice.** In the fair version, degraded sweeps are concentrated on one Decoy, so the errors push in one direction (it looks better than the Prize).

**Grounds.** The currency thesis says that reasons matter because they bear on what a result shows. Random noise cancels out under pooling, so the original E10 never tested reason-giving. Systematic error is exactly the case where a reason (the instrument flag) changes what a result signifies.

**Evidence.** With raw results only, lock-in on dense graphs is 72–98%. With flags, correct consensus rises to 0.4–0.97 and denser networks do better.

**Weak point.** The flag carries information the receivers would otherwise lack.

**Reply.** That is the point of exchanging reasons, but the paper should claim only that reason-exchange carries information about significance which result-exchange drops. It should not claim that reasons help beyond the information they carry.

## 12. What remains

- Fix the hard gate.
- Label Phase 0 as exploratory and preregister the LLM phase.
- Report the dependence on replacement, decay and claim entry in the main text, not in an appendix.
- In Phase 1, measure how LLM agents actually weigh peers' assertions. That fixes which regime of section 1 the agents are in.

## References

- Bratman, M. (2014). *Shared Agency*. Oxford University Press.
- DeMarzo, P., Vayanos, D. and Zwiebel, J. (2003). Persuasion bias, social influence, and unidimensional opinions. *Quarterly Journal of Economics* 118(3).
- Goldman, A. (2001). Experts: which ones should you trust? *Philosophy and Phenomenological Research* 63(1).
- Harman, G. (1973). *Thought*. Princeton University Press.
- Zollman, K. (2007). The communication structure of epistemic communities. *Philosophy of Science* 74(5).
