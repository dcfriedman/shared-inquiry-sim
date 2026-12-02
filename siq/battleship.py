"""Noisy sonar Battleship (v1.4 §3), stage 1: myopic Bayesian agents with free data sharing.

Everything is vectorized over R independent runs at once: arrays have shape
(R, N, S) = (runs, agents, sectors).

Stage 1 implements only what the Zollman check needs:
  * the environment (Prize, two Decoys, six Water sectors; honest or mimic decoys),
  * Beta-Binomial agents who always sweep their current lead (the "floor"),
  * free data sharing along a network (each agent updates on its own and its
    neighbours' raw sweep results), and
  * the outcome measures of v1.4 §9 that apply here.
Claim sharing, hearings, coordination, settling and rivals come in later stages.
"""
from dataclasses import dataclass
import numpy as np

S = 9  # sectors


@dataclass
class Params:
    N: int = 15                # agents
    T: int = 60                # rounds
    theta_star: float = 0.50   # Prize contact rate
    eps: float = 0.10          # Decoy gap: Decoy mean is theta_star - eps
    theta0: float = 0.10       # Water contact rate
    n: int = 10                # pings per sweep
    mimic: bool = False        # False: honest binomial Decoys; True: bursty beta-binomial Decoys
    mimic_conc: float = 4.0    # concentration of the mimic Decoy's per-sweep rate (lower = burstier)
    prior_max: float = 4.0     # Zollman-style random priors: alpha, beta ~ Uniform(0, prior_max]
    consensus_share: float = 0.9
    consensus_rounds: int = 5


def draw_layout(R, rng):
    """Per run: one Prize sector and two distinct Decoy sectors, chosen at random.
    Returns kind[R, S] with 2 = Prize, 1 = Decoy, 0 = Water."""
    kind = np.zeros((R, S), dtype=np.int8)
    perm = np.argsort(rng.random((R, S)), axis=1)
    rows = np.arange(R)
    kind[rows, perm[:, 0]] = 2
    kind[rows, perm[:, 1]] = 1
    kind[rows, perm[:, 2]] = 1
    return kind


def mean_rates(kind, p: Params):
    """True mean contact rate of every sector, shape (R, S)."""
    rates = np.full(kind.shape, p.theta0)
    rates[kind == 1] = p.theta_star - p.eps
    rates[kind == 2] = p.theta_star
    return rates


def sweep(lead, kind, p: Params, rng):
    """Each agent sweeps sector lead[r, i] with n pings. Returns contacts[R, N]."""
    R, N = lead.shape
    k = np.take_along_axis(kind, lead, axis=1)            # kind of swept sector, (R, N)
    rate = np.where(k == 2, p.theta_star, np.where(k == 1, p.theta_star - p.eps, p.theta0))
    if p.mimic:
        # Decoys draw a fresh rate each sweep from Beta with the Decoy's mean, so results come in bursts.
        m = p.theta_star - p.eps
        burst = rng.beta(m * p.mimic_conc, (1 - m) * p.mimic_conc, size=(R, N))
        rate = np.where(k == 1, burst, rate)
    return rng.binomial(p.n, rate)


def leads_of(alpha, beta, rng):
    """Lead = sector with the highest posterior mean; ties broken at random."""
    mean = alpha / (alpha + beta)
    jitter = rng.random(mean.shape) * 1e-9
    return np.argmax(mean + jitter, axis=2)


def share_update(alpha, beta, A, lead, c, n):
    """Free data sharing: agent i adds the contacts and misses of every agent j with
    A[i, j] = 1 (itself included) to its counts for the sector j swept. In place."""
    R, N = lead.shape
    onehot = np.zeros((R, N, alpha.shape[2]))
    np.put_along_axis(onehot, lead[..., None], 1.0, axis=2)
    alpha += np.einsum("ij,rjs->ris", A, onehot * c[..., None])
    beta += np.einsum("ij,rjs->ris", A, onehot * (n - c)[..., None])


def run(A, p: Params, R=1000, seed=0, record=False):
    """Run R independent episodes of myopic agents with free data sharing on adjacency A.

    Update rule (the whole of stage 1's social learning): after everyone sweeps,
    agent i adds to its Beta counts for sector s the contacts and misses of every
    agent j with A[i, j] = 1 (itself included) who swept s this round.
    """
    rng = np.random.default_rng(seed)
    N = p.N
    assert A.shape == (N, N)
    kind = draw_layout(R, rng)
    rates = mean_rates(kind, p)
    prize = np.argmax(kind == 2, axis=1)                    # (R,)
    alpha = rng.uniform(0, p.prior_max, size=(R, N, S)) + 1e-6
    beta = rng.uniform(0, p.prior_max, size=(R, N, S)) + 1e-6

    regret = np.zeros(R)
    lead_hist = np.zeros((p.T, R, N), dtype=np.int8)
    for t in range(p.T):
        lead = leads_of(alpha, beta, rng)                   # (R, N)
        lead_hist[t] = lead
        c = sweep(lead, kind, p, rng)                       # (R, N)
        regret += (p.theta_star - np.take_along_axis(rates, lead, axis=1)).sum(axis=1)
        share_update(alpha, beta, A, lead, c, p.n)

    final_lead = leads_of(alpha, beta, rng)
    out = summarize(lead_hist, final_lead, kind, prize, regret, p)
    if record:
        out["lead_hist"] = lead_hist
        out["kind"] = kind
    return out


def summarize(lead_hist, final_lead, kind, prize, regret, p: Params):
    T, R, N = lead_hist.shape
    on_prize = (lead_hist == prize[None, :, None]).mean(axis=2)          # (T, R) share leading Prize
    last = slice(T - p.consensus_rounds, T)
    correct = (on_prize[last] >= p.consensus_share).all(axis=0)
    # Decoy lock-in: at least 90% lead the same Decoy in every one of the last rounds
    decoy_lock = np.zeros(R, dtype=bool)
    for d in range(S):
        is_decoy = kind[:, d] == 1
        share_d = (lead_hist[last] == d).mean(axis=2)                     # (k, R)
        decoy_lock |= is_decoy & (share_d >= p.consensus_share).all(axis=0)
    # Transient diversity: entropy of leads per round, averaged over rounds
    ent = np.zeros((T, R))
    for s in range(S):
        q = (lead_hist == s).mean(axis=2)
        ent -= q * np.log(np.where(q > 0, q, 1.0))
    # Lost discovery is defined on credences in the design; stage 1 uses a lead-based proxy:
    # some agent led with the Prize at some point but the community did not reach correct consensus.
    ever_prize = (lead_hist == prize[None, :, None]).any(axis=(0, 2))
    return {
        "correct": correct,
        "decoy_lock": decoy_lock,
        "regret": regret / (N * T),                                       # per agent-round
        "final_share_prize": (final_lead == prize[:, None]).mean(axis=1),
        "diversity": ent.mean(axis=0),
        "lost_discovery": ever_prize & ~correct,
    }
