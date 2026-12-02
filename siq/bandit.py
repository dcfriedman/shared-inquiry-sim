"""Zollman's two-armed bandit (second environment, v1.4 §6), stage 1.

Version used (the common one in the follow-up literature, e.g. Rosenstock, Bruner
& O'Connor 2017): arm A pays off with known probability 0.5; arm B pays off with
unknown probability 0.5 + eps, so B is better. Each agent has a Beta prior over B,
with alpha, beta ~ Uniform(0, prior_max]. Each round an agent tries B (n trials)
if its expected value for B exceeds 0.5, otherwise it plays A, which teaches nothing.
Results on B are shared with neighbours.

If every agent's expectation for B falls below 0.5, nobody ever tries B again and
the community is stuck on the worse arm for good. A run counts as correct if at
the end every agent expects B to beat A.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class BParams:
    N: int = 15
    T: int = 1000
    eps: float = 0.01
    n: int = 10
    prior_max: float = 4.0


def run(A, p: BParams, R=2000, seed=0):
    rng = np.random.default_rng(seed)
    N = p.N
    a = rng.uniform(0, p.prior_max, size=(R, N)) + 1e-6
    b = rng.uniform(0, p.prior_max, size=(R, N)) + 1e-6
    absorbed_wrong = np.zeros(R, dtype=bool)
    settle_round = np.full(R, p.T)
    for t in range(p.T):
        tries_B = (a / (a + b)) > 0.5                        # (R, N)
        newly_dead = ~tries_B.any(axis=1) & ~absorbed_wrong
        absorbed_wrong |= newly_dead
        settle_round[newly_dead] = t
        if absorbed_wrong.all():
            break
        succ = rng.binomial(p.n, 0.5 + p.eps, size=(R, N)) * tries_B
        fail = (p.n * tries_B) - succ
        a += succ @ A.T          # a[r, i] += sum_j A[i, j] * succ[r, j]
        b += fail @ A.T
    correct = ((a / (a + b)) > 0.5).all(axis=1)
    return {"correct": correct, "stuck_on_worse": absorbed_wrong, "settle_round": settle_round}
