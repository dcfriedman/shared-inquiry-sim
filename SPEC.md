# Simulator spec, in plain English (stage 1)

This file says what the code does, rule by rule, so it can be checked without reading Python.
Each rule names the function that implements it. Design references are to draft v1.4.

## Networks (`siq/graphs.py`)
- Fifteen agents. Graphs: empty (nobody sees anybody), cycle (2 neighbours each), random with mean
  degree 4 and 8, three tight teams of five joined by single bridges (mean degree 4.4), complete (14).
- Every agent always sees its own results (the graph includes self-links).
- The random graphs are one fixed draw each (seed 7). **To do:** average over several draws in the confirmatory runs.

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
- **Lost discovery:** some agent led with the Prize at some point, but there was no correct consensus.
  *Deviation:* the design defines this by credence ≥ 0.5; stage 1 uses leads. Fix in stage 2.

## Two-armed bandit (`siq/bandit.py`; v1.4 second environment)
- Arm A pays 0.5, known. Arm B pays 0.5 + ε, unknown. Agents hold a Beta belief about B, started at random as above.
- Each round an agent tries B n times if it expects B to beat 0.5; otherwise it plays A and learns nothing.
- Results on B are shared along the network as above.
- If everyone comes to expect B to be worse, nobody tries B again: the community is stuck on the worse arm for good.
- **Correct:** at the end (1,000 rounds) every agent expects B to beat A.
- This is the known-arm version used in much of the follow-up literature; Zollman (2010) also studied a version
  where both arms are unknown.

## Known limits of stage 1
- "Correct consensus" needs 90% of agents to agree, so the empty graph almost never counts as correct.
  That is expected: isolated agents don't converge on anything together. The proper reference for the
  empty graph is the share of isolated agents who are right and their pass@n (stage 2, U1 in v1.4).
- Only free data sharing. Claim sharing, bounded attention, hearings, coordination, settling and rivals come next.
