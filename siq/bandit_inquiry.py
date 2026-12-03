"""Second environment (v1.8 §6): Zollman's two-armed bandit with claim sharing, hearings and the updater rivals.

Both arms unknown (Zollman 2010): arm 1 pays off with 0.5 + eps, arm 0 with 0.5. Each agent holds Beta beliefs about both arms
(random priors on (0, 4]) and each round pulls its lead arm n times. Under claim sharing it hears only its neighbours' lead and
coarse confidence; claims add decaying pseudo-successes to the claimed arm (kappa, delta), as in Battleship.
Protocols:
  pooled      claims counted as votes
  standing    a claim for the other arm is owed a hearing: on hearing rounds (every other round) the agent pulls the claimed
              arm until it has pulled it h times; then its own evidence replaces the claim (verified bonus omega if its own
              data now favour that arm). Defeat on own data as in Battleship.
  sophisticated  an arm claimed by several partners counts once, at the highest confidence (weight soph_k)
  data        free data sharing: neighbours' raw results (Zollman's original)
Team answer: the plurality of final leads; correct if it is arm 1.
"""
from dataclasses import dataclass
import numpy as np
from . import battleship as bs


@dataclass
class BIParams:
    N: int = 15
    T: int = 200
    eps: float = 0.05
    n: int = 10
    prior_max: float = 4.0
    protocol: str = "pooled"     # pooled | standing | sophisticated | data
    kappa: float = 2.0
    delta: float = 0.9
    h: int = 2
    omega: float = 0.5
    tau: float = 0.8
    soph_k: float = 0.25


def _pbeat(a, b, i, j):
    m = a / (a + b); v = a * b / ((a + b) ** 2 * (a + b + 1))
    z = (np.take_along_axis(m, i[..., None], 2) - np.take_along_axis(m, j[..., None], 2))[..., 0]
    z /= np.sqrt(np.take_along_axis(v, i[..., None], 2) + np.take_along_axis(v, j[..., None], 2) + 1e-12)[..., 0]
    return 0.5 * (1 + bs._erf(z / np.sqrt(2)))


def run(A, p: BIParams, R=1000, seed=0):
    rng = np.random.default_rng(seed)
    N = p.N; eye = np.eye(N); off = A - eye
    rate = np.array([0.5, 0.5 + p.eps])
    a_d = rng.uniform(0, p.prior_max, (R, N, 2)) + 1e-6
    b_d = rng.uniform(0, p.prior_max, (R, N, 2)) + 1e-6
    pseudo = np.zeros((R, N, 2))
    pulls = np.zeros((R, N, 2))
    for t in range(p.T):
        a, b = a_d + pseudo, b_d
        lead = np.argmax(a / (a + b) + rng.random((R, N, 2)) * 1e-9, axis=2)
        other = 1 - lead
        pconf = _pbeat(a, b, lead, other)
        conf = bs.coarse(pconf, (0.7, 0.9))
        arm = lead.copy()
        if p.protocol == "standing" and t % 2 == 0:
            # owed: some neighbour claims the other arm; heard once the agent has pulled that arm h times;
            # defeated early (no hearing needed) if its own data already make its lead decisive (P >= 0.9)
            claims_other = (off[None] * (lead[:, None, :] != lead[:, :, None])).sum(axis=2) > 0
            unheard = np.take_along_axis(pulls, other[..., None], 2)[..., 0] < p.h
            decisive = _pbeat(a_d, b_d, lead, other) >= 0.9
            go = claims_other & unheard & ~decisive
            arm = np.where(go, other, lead)
        succ = rng.binomial(p.n, rate[arm])
        oh = np.zeros((R, N, 2)); np.put_along_axis(oh, arm[..., None], 1.0, axis=2)
        np.put_along_axis(pulls, arm[..., None], np.take_along_axis(pulls, arm[..., None], 2) + 1, axis=2)
        W = np.broadcast_to(A if p.protocol == "data" else eye, (R, N, N))
        a_d += np.einsum("rij,rjs->ris", W, oh * succ[..., None])
        b_d += np.einsum("rij,rjs->ris", W, oh * (p.n - succ)[..., None])
        if p.protocol == "data":
            continue
        ohl = np.zeros((R, N, 2)); np.put_along_axis(ohl, lead[..., None], 1.0, axis=2)
        contrib = off[None, :, :, None] * (ohl * conf[..., None])[:, None, :, :]          # (R, i, j, arm)
        if p.protocol == "sophisticated":
            add = p.soph_k * contrib.max(axis=2)
        else:
            w = np.broadcast_to(off[None], (R, N, N)).copy()
            if p.protocol == "standing":
                # own check replaces a heard claim (agreeing claims too, once the agent has pulled that arm h times);
                # verified bonus if the agent's own data favour the claimed arm
                heard = np.take_along_axis(np.broadcast_to(pulls[:, :, None, :], (R, N, N, 2)),
                                           np.broadcast_to(lead[:, None, :, None], (R, N, N, 1)), 3)[..., 0] >= p.h
                own_fav = np.argmax(a_d / (a_d + b_d), axis=2)
                concur = own_fav[:, :, None] == lead[:, None, :]
                w = w * ~heard + p.omega * w * (heard & concur)
            add = np.einsum("rij,rjs->ris", w, ohl * conf[..., None])
        pseudo = p.delta * pseudo + p.kappa * add
    a = a_d + pseudo
    final = np.argmax(a / (a + b_d) + rng.random((R, N, 2)) * 1e-9, axis=2)
    team = (final.mean(axis=1) > 0.5) | ((final.mean(axis=1) == 0.5) & (rng.random(R) < 0.5))
    return {"team_correct": team, "share": final.mean(axis=1), "lock_wrong": (final == 0).all(axis=1)}
