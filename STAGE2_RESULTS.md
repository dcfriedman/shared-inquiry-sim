# Stage 2 results: cascades under claim sharing, and the equal-budget references

Figure: `results/stage2_cascades.png`. Data: `results/stage2_*.csv`. 1,000 runs per cell; random graphs averaged over 5 draws.

## 1. Claim sharing produces cascades, and they get worse with density (H1's claim half holds)
Team answer correct (Decoy lock-in), medium difficulty, 60 rounds:

| | cycle | random 4 | teams | random 8 | complete |
|---|---|---|---|---|---|
| free data | 1.00 (0.00) | 1.00 (0.00) | 1.00 (0.00) | 0.99 (0.00) | 0.94 (0.06) |
| claims, κ = 1 | 1.00 (0.00) | 1.00 (0.00) | 1.00 (0.00) | 0.97 (0.02) | 0.89 (0.10) |
| claims, κ = 2 | 1.00 (0.00) | 0.97 (0.02) | 0.98 (0.01) | 0.84 (0.14) | 0.64 (0.36) |
| claims, κ = 4 | 0.99 (0.00) | 0.85 (0.14) | 0.88 (0.09) | 0.63 (0.36) | 0.51 (0.47) |

- Lock-in rises steadily with density, and with κ. Unlike free data sharing, there is no inverted U: the cycle is best.
- **Cascades are permanent:** the numbers at 120 rounds are essentially the same.
- **Claims make easy problems hard.** On the easy level (ε = 0.2), free data sharing never fails, but claims with κ = 4 on
  the complete graph lock onto a Decoy in 35% of runs.
- How strong a cascade is depends on κ relative to pings per sweep: the medium level (n = 5) cascades more than the hard
  level (n = 10) at the same κ, because each agent's own data counts for less.

## 2. Dense claim sharing can do worse than agents who never talk
- Isolated agents' majority vote is right 77% of the time (hard), 92% (medium), 100% (easy).
- With κ = 4 on the complete graph, the team is right only 59% (hard) and 51% (medium), below the vote of agents who
  never communicate: interaction makes the group worse at equal cost. With κ = 2 the complete graph falls below the
  vote on medium and easy.
- Every sparser network, and free data sharing everywhere except the complete graph, beats the isolated vote. So
  level 2 of the ladder is a real bar here.

## 3. Level 3 is unreachable in shared-evidence Battleship (important for the design)
- Pass@15 of isolated agents is 1.00 at every difficulty: with 15 agents and only 9 sectors, at least one isolated agent
  almost always ends up leading the Prize. (Even random guessing would give 1 − (8/9)^15 ≈ 0.83.)
- So "beats pass@n" can't distinguish protocols when every agent can see the whole ocean. This matches He, Cai et al.: with
  shared information, pass@n saturates. **Level 3 is informative only in the split-evidence regime** (H7, D13). For H1–H6
  the meaningful ladder bar is the isolated majority vote (level 2).
- *Design change suggested:* say this explicitly in v1.4 §5 and §8, and treat level 2 as the ladder test for H1–H6.

## 4. Bounded attention (b = 2) bites only weakly
- Reading two random neighbours' data each round supplies a lot of real evidence. Even at κ = 4 the complete graph locks
  in only 11% (hard) and 10% (medium), against 40–47% under pure claims.
- With b = 1 it bites more (complete graph, medium, κ = 4: 23% lock-in vs 12% at b = 2).
- *Design change suggested:* make b = 1 primary for the bounded-attention regime, or H2's bounded-attention arm will have
  little penalty for standing to remove. (b = 1–4 is already in the parameter maps.)

## Calibration recommendation
- **κ = 2** as primary: a real cascade problem (complete graph lock-in 19% hard, 36% medium) without swamping everything.
  Report κ = 1 and 4 in the parameter maps.
- Difficulty levels as in stage 1: hard ε = 0.05 (n = 10), medium ε = 0.1 (n = 5), easy ε = 0.2 (n = 5).
- Horizon: 60 rounds suffices for cascades (they don't change by 120); keep 120 for the slow sparse graphs under free data.

## Phase 0 gate status
H1 passes in both halves: pooled data replicates Zollman, and pooled claims lock in more with density. Next is stage 3:
hearings (standing, reputation, earned hearing, random hearing) and Mutual Responsiveness, which is where shared inquiry
first enters the model.
