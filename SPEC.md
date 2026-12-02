# Simulator spec, in plain English (stages 1–3)

This file says what the code does, rule by rule, so it can be checked without reading Python.
Each rule names the function that implements it. Design references are to draft v1.4.

## Networks (`siq/graphs.py`)
- Fifteen agents. Graphs: empty (nobody sees anybody), cycle (2 neighbours each), random with mean
  degree 4 and 8, three tight teams of five joined by single bridges (mean degree 4.4), complete (14).
- Every agent always sees its own results (the graph includes self-links).
- Stage 1 used one fixed draw of each random graph; from stage 2 on, results average over 5 draws.

## Battleship environment (`siq/battleship.py`)
- Nine sectors. Each run places one Prize, two Decoys and six Water sectors at random (`draw_layout`).
- A sweep is n pings; each ping returns a contact with the sector's rate (`sweep`):
  Prize 0.50, Decoy 0.50 − ε, Water 0.10.
- Honest Decoys use that rate every sweep. Mimic Decoys draw a fresh rate each sweep from a Beta
  distribution with the same mean (concentration 4), so their results come in bursts.

## Agents (stage 1: the "floor" agent of v1.4 §5)
- Each agent keeps, for every sector, a Beta(α, β) belief about its contact rate.
- Starting beliefs are random, as in Zollman: α and β each drawn uniformly from (0, 4].
  This makes early beliefs vary a lot, so agents start out in different places.
- Lead = the sector with the highest expected rate α/(α+β); ties broken at random (`leads_of`).
- Each round every agent sweeps its lead. It never explores on purpose.

## Free data sharing (`share_update`)
- After everyone sweeps, each agent adds to its counts for a sector the contacts and misses of
  every agent it is linked to (itself included) who swept that sector this round.
- Worked example (checked in `tests/test_stage1.py`): on a line 0–1–2, if agents 0 and 1 sweep
  sector 4 and get 3/10 and 5/10, agent 0 adds 8 contacts and 12 misses to sector 4.
- A step-by-step trace of a real run is in `results/trace_example.txt`.

## Outcomes (`summarize`; v1.4 §9)
- **Correct consensus:** at least 90% of agents lead the Prize in each of the last 5 rounds.
- **Decoy lock-in:** at least 90% lead the same Decoy in each of the last 5 rounds.
- **Regret:** per agent-round, 0.50 minus the true rate of the sector swept.
- **Transient diversity:** entropy of the spread of leads, averaged over rounds.
- **Lost discovery:** see stage 2 below (now credence-based, as in the design).

## Two-armed bandit (`siq/bandit.py`; v1.4 second environment)
- Arm A pays 0.5, known. Arm B pays 0.5 + ε, unknown. Agents hold a Beta belief about B, started at random as above.
- Each round an agent tries B n times if it expects B to beat 0.5; otherwise it plays A and learns nothing.
- Results on B are shared along the network as above.
- If everyone comes to expect B to be worse, nobody tries B again: the community is stuck on the worse arm for good.
- **Correct:** at the end (1,000 rounds) every agent expects B to beat A.
- This is the known-arm version used in much of the follow-up literature; Zollman (2010) also studied a version
  where both arms are unknown.

## Claim sharing (stage 2; `claim_update`, `confidence`, `coarse`)
- Agents see only their neighbours' **lead** and a **coarse confidence**, never their data.
- Confidence: the probability (normal approximation) that the agent's lead has a higher rate than its
  runner-up. Below 0.7 is low (1/3), 0.7–0.9 medium (2/3), 0.9 and above high (1).
- **Pooled uptake (v1.4 §4):** every claim an agent hears adds κ × confidence pseudo-contacts to the
  claimed sector, every round. A claim adds no misses: it carries no data. Because an agent's lead is
  partly built from claims it heard, and neighbours hear its lead, one early result can echo around
  the network and look like many independent ones. That is the cascade mechanism.
- *Modelling choice to check:* pseudo-contacts go to the contact count only, as the design's wording says.
  An alternative would add them as pseudo-pings at the Prize rate (contacts and misses). The first makes
  claims stronger. κ is calibrated against it (below).
- Agents still learn from their own sweeps.

## Bounded attention (stage 2; `attention_mask`, `data_update`)
- Each round an agent takes in the raw data of at most b neighbours (b = 2), chosen at random under
  pooling. Every other neighbour reaches it only as a claim, as above.

## Team answer and the equal-budget references (stage 2)
- **Team answer:** the plurality of agents' final leads (ties at random). This stands in until stage 3
  adds settling.
- **Isolated ensemble:** the same agents on the empty graph. Every protocol so far spends one sweep per
  agent per round, so all budgets are equal (n_B = 15). From the isolated run: **one agent alone** (share of
  isolated agents whose final lead is the Prize), **majority vote** (their plurality is the Prize) and
  **pass@15** (at least one of them leads the Prize).
- **Lost discovery** is now defined as in the design: some agent led the Prize with confidence ≥ 0.5,
  but the community did not reach correct consensus.
- Random graphs are now averaged over 5 draws.

## Hearings and Mutual Responsiveness (stage 3; `siq/inquiry.py`)
- **Who is owed a hearing:** nobody (pooled, reputation); every partner (standing); partners whose track record is above
  the median of the agent's partners (earned); a random half of partners, redrawn each round (random control).
  A claim that agrees with the agent's own lead needs no hearing.
- **Track record:** the share of a partner's last 10 claims that match what the agent now leads with.
- **Reputation weighting:** a claim's pseudo-contacts are scaled by the partner's record relative to the average.
- **Hearing:** a claim is heard once the agent has swept the claimed sector h = 2 times (earlier sweeps count); under
  bounded attention, reading the partner's data on that sector also counts. While a claim is unheard, the agent's
  default sweep, on hearing rounds, is the least-tested unheard claimed sector.
- **Defeat:** a heard claim is defeated when, on the agent's own data, P(its lead beats the claimed sector) ≥ τ = 0.8;
  an unheard claim only if that probability is ≥ τ_d = 0.9. A defeated claim reopens if the partner changes its claim
  or makes it with higher confidence.
- **Mutual Responsiveness:** agents announce intended sweeps, then finalize one at a time in random order. An agent about
  to give a hearing on a sector q = 2 or more neighbours are already sweeping moves to another uncrowded unheard claim, or
  to its own lead. Announcing costs γ = 0.1 of the round's pings.
- **Shared verdicts (decided, stage 3b):** under MR, each neighbour who has heard a sector adds ρ = 0.5 hearing units to my
  count for that sector, so partners' checks can spare some of mine.
- **MR dividing sectors (decided, stage 3b):** under free data sharing only, MR may move any sweep; candidates are the agent's
  own lead, its unheard live claims and its three most plausible sectors.
- **Matched controls (stage 3b):** random hearing with the share of partners tuned to match earned hearing's volume; matched
  random exploration (`explore`): on hearing rounds, a random off-lead sweep with a rate set to match standing's volume.
- **Mixed reliability:** optionally, some agents have noisier instruments (Water at 0.30).
- **Claims over time (decided):** claims accumulate as pseudo-contacts but decay by δ = 0.9 a round; κ = 2.
- **After a hearing (decided):** the agent's own check replaces the claim; if its own data now favour the claimed sector,
  the claim keeps ω = 0.5 of its normal weight (a verified bonus).
- **Hearing order (decided):** hearings take priority at most every other round, alternating with tests of the agent's lead.
- Other flags kept for robustness checks: `claim_mode` (accumulate / current / decay), `heard_replaces`, `omega`,
  `hear_every`, `hear_min_conf`, `defeat_on`, `mr_scope`. See STAGE3_NOTES.md for the exploration behind the decisions.

## Rivals (stage 5; `do=` in `siq/inquiry.py`)
- **thompson:** sweep the sector with the highest draw from Beta(α/T, β/T) (T tuned). Claims pooled.
- **egreedy:** sweep the lead, except with chance ε a random other sector (ε tuned). Claims pooled.
- **sophisticated:** like pooling, but a sector claimed by several partners counts once, at the highest confidence among them
  (weight multiplier tuned): agreeing claims are treated as possible echoes.
- **credit:** sweep the sector maximizing credence / (1 + neighbours seen on it last round)^c (c tuned). Claims pooled.
- **scheduler:** an authority sees every agent's lead and confidence and assigns each agent a sector, in proportion to the
  confidence-weighted tally, with a share x spread uniformly (x tuned). Costs γ like an announcement round.
- **review:** a new claim gets one random neighbour as referee, who owes it a hearing; the claim circulates (counts for others)
  only once the referee hears it and does not defeat it, or already leads with it.
- **institution:** scheduler plus review; review duties take precedence over assignments.
- **Tuning parity:** `scripts/stage5_tune.py` tunes every protocol, standing included (h, ω), by the same grid search on
  calibration seeds.

## Known limits
- "Correct consensus" needs 90% of agents to agree, so the empty graph almost never counts as correct.
  That is expected: isolated agents don't converge on anything together; stage 2 adds the proper references.
- Not yet built: settling, split evidence, complementary reliability, rivals. Hearing volumes are not yet matched between levels (see STAGE3_RESULTS.md).
