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
    # stage 2: information regime (v1.4 §3)
    regime: str = "data"       # "data" (free data sharing), "claims" (claim sharing), "bounded" (bounded attention)
    kappa: float = 1.0         # pseudo-contacts added per unit of claim confidence
    b: int = 2                 # bounded attention: neighbours whose data an agent can take in per round
    conf_cuts: tuple = (0.7, 0.9)   # P(lead beats runner-up) cut-offs for low / medium / high confidence
    # E10: currency of exchange. A share of sweeps are degraded (contacts inflated); the sweeper privately sees a noisy flag.
    degrade_p: float = 0.0      # chance a sweep is degraded
    degrade_boost: float = 0.3  # a degraded sweep's contact rate is raised by this (capped at 0.9)
    flag_acc: float = 0.8       # chance the sweeper's flag is right
    currency: str = ""          # "" (use regime) | "claims" | "data" | "data_flag" | "data_oracle"
    degrade_target: str = "any" # "any": any sweep may be degraded; "decoy": only sweeps of one Decoy are, so the errors are
                                #   systematic and make that Decoy look better than the Prize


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


def confidence(alpha, beta, lead):
    """Coarse confidence of each agent in its lead (v1.4 §3, claim sharing).

    p = probability (normal approximation to the two Betas) that the lead's rate exceeds the
    runner-up's. Returns p, shape (R, N)."""
    a, b_ = alpha, beta
    m = a / (a + b_)
    v = a * b_ / ((a + b_) ** 2 * (a + b_ + 1))
    m1 = np.take_along_axis(m, lead[..., None], 2)[..., 0]
    v1 = np.take_along_axis(v, lead[..., None], 2)[..., 0]
    m_other = m.copy()
    np.put_along_axis(m_other, lead[..., None], -np.inf, 2)
    second = np.argmax(m_other, axis=2)
    m2 = np.take_along_axis(m, second[..., None], 2)[..., 0]
    v2 = np.take_along_axis(v, second[..., None], 2)[..., 0]
    z = (m1 - m2) / np.sqrt(v1 + v2 + 1e-12)
    return 0.5 * (1 + _erf(z / np.sqrt(2)))


def _erf(x):
    # Abramowitz-Stegun 7.1.26 (max error 1.5e-7); avoids a scipy dependency
    t = 1 / (1 + 0.3275911 * np.abs(x))
    y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return np.sign(x) * y


def coarse(p, cuts):
    """Low, medium, high confidence -> 1/3, 2/3, 1."""
    return np.where(p >= cuts[1], 1.0, np.where(p >= cuts[0], 2 / 3, 1 / 3))


def attention_mask(A, R, b, rng):
    """Bounded attention: for each run and agent, pick at random up to b neighbours (not itself)
    whose raw data it takes in this round. Returns M[R, N, N] with M[r, i, j] = 1 if i reads j's data."""
    N = A.shape[0]
    off = A - np.eye(N)
    score = rng.random((R, N, N)) + (off[None] - 1) * 10     # non-neighbours sink to the bottom
    rank = np.argsort(-score, axis=2)
    M = np.zeros((R, N, N))
    for k in range(b):
        idx = rank[:, :, k:k + 1]
        np.put_along_axis(M, idx, 1.0, axis=2)
    return M * off[None]                                     # drop picks that were not neighbours


def data_update(alpha, beta, W, lead, c, n):
    """Like share_update, but with a per-run weight matrix W[R, N, N] (who reads whose data)."""
    R, N = lead.shape
    onehot = np.zeros((R, N, alpha.shape[2]))
    np.put_along_axis(onehot, lead[..., None], 1.0, axis=2)
    alpha += np.einsum("rij,rjs->ris", W, onehot * c[..., None])
    beta += np.einsum("rij,rjs->ris", W, onehot * (n - c)[..., None])


def claim_update(alpha, W, lead, conf, kappa):
    """Pooled claims: each claim a reader takes in (W[r, i, j] = 1) adds kappa * confidence
    pseudo-contacts to the claimed sector. Counting a claim as a contact is what lets echoes
    of one early result look like independent support (cascades). In place."""
    R, N = lead.shape
    onehot = np.zeros((R, N, alpha.shape[2]))
    np.put_along_axis(onehot, lead[..., None], 1.0, axis=2)
    alpha += kappa * np.einsum("rij,rjs->ris", W, onehot * conf[..., None])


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
    found = np.zeros(R, dtype=bool)          # some agent led the Prize with confidence >= 0.5
    eye = np.eye(N)
    off = (A - eye)[None]
    for t in range(p.T):
        lead = leads_of(alpha, beta, rng)                   # (R, N)
        lead_hist[t] = lead
        pconf = confidence(alpha, beta, lead)
        found |= ((lead == prize[:, None]) & (pconf >= 0.5)).any(axis=1)
        if p.degrade_p > 0:
            k_ = np.take_along_axis(kind, lead, axis=1)
            base_rate = np.where(k_ == 2, p.theta_star, np.where(k_ == 1, p.theta_star - p.eps, p.theta0))
            deg = rng.random((R, N)) < p.degrade_p
            if p.degrade_target == "decoy":
                d1 = np.argmax(kind == 1, axis=1)
                deg &= (lead == d1[:, None])
            c = rng.binomial(p.n, np.where(deg, np.minimum(0.9, base_rate + p.degrade_boost), base_rate))
            flag = np.where(rng.random((R, N)) < p.flag_acc, deg, ~deg)
        else:
            c = sweep(lead, kind, p, rng)                       # (R, N)
        regret += (p.theta_star - np.take_along_axis(rates, lead, axis=1)).sum(axis=1)
        if p.currency:
            # own data always minus own flagged sweeps; neighbours' data or claims according to the currency
            own_keep = ~flag
            if p.currency == "claims":
                data_update(alpha, beta, eye[None] * own_keep[:, None, :], lead, c, p.n)
                claim_update(alpha, np.broadcast_to(off, (R, N, N)), lead, coarse(pconf, p.conf_cuts), p.kappa)
            else:
                if p.currency == "data":
                    keep_nb = np.ones((R, N), bool)
                elif p.currency == "data_flag":
                    keep_nb = ~flag                                   # the flag travels with the data
                else:                                                 # data_oracle: true degradation status is public
                    keep_nb = ~deg
                W = (off * keep_nb[:, None, :]) + eye[None] * own_keep[:, None, :]
                data_update(alpha, beta, W, lead, c, p.n)
        elif p.regime == "data":
            share_update(alpha, beta, A, lead, c, p.n)
        elif p.regime == "claims":
            # own data only; every neighbour's claim (lead, coarse confidence) as pseudo-contacts
            share_update(alpha, beta, eye, lead, c, p.n)
            claim_update(alpha, np.broadcast_to(off, (R, N, N)), lead, coarse(pconf, p.conf_cuts), p.kappa)
        elif p.regime == "bounded":
            # own data plus the data of up to b random neighbours; the rest arrive as claims
            Mread = attention_mask(A, R, p.b, rng)
            data_update(alpha, beta, Mread + eye[None], lead, c, p.n)
            claim_update(alpha, off - Mread, lead, coarse(pconf, p.conf_cuts), p.kappa)
        else:
            raise ValueError(p.regime)

    final_lead = leads_of(alpha, beta, rng)
    out = summarize(lead_hist, final_lead, kind, prize, regret, p)
    out["lost_discovery"] = found & ~out["correct"]
    out["found"] = found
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
    # Team answer (stage 2, before settling exists): the plurality of final leads, ties at random
    counts = np.zeros((R, S))
    for s_ in range(S):
        counts[:, s_] = (final_lead == s_).sum(axis=1)
    team = np.argmax(counts + np.random.default_rng(0).random(counts.shape) * 1e-6, axis=1)
    return {
        "team_correct": team == prize,
        "any_correct": (final_lead == prize[:, None]).any(axis=1),
        "correct": correct,
        "decoy_lock": decoy_lock,
        "regret": regret / (N * T),                                       # per agent-round
        "final_share_prize": (final_lead == prize[:, None]).mean(axis=1),
        "diversity": ent.mean(axis=0),
        "lost_discovery": ever_prize & ~correct,
    }
