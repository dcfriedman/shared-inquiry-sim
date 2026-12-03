"""Stage 3: hearings (Directed Openness) and Mutual Responsiveness (v1.5 §4).

Builds on battleship.py (environment, beliefs, claim updates). One episode loop, vectorized over R runs.

Directed Openness levels (`do`):
  "pooled"      claims count as kappa-weighted pseudo-contacts; no hearing is owed
  "reputation"  claims weighted by the partner's track record; no hearing
  "earned"      equal weight; a hearing is owed only to partners whose record is above the median
  "standing"    equal weight; a hearing is owed to every partner
  "random"      equal weight; a hearing is owed to a random half of partners, redrawn each round
                (the matched-volume control for "earned", v1.5 §5)

Mutual Responsiveness (`mr`): announce intended sweeps, then finalize one at a time in random order;
an agent whose intended sector is already being swept by q or more of its neighbours this round moves to
its next preferred sector that is not crowded. Announcing costs a fraction gamma of the round's pings.
"""
from dataclasses import dataclass, field
import numpy as np
from . import battleship as bs

S = bs.S


@dataclass
class IParams(bs.Params):
    do: str = "pooled"          # pooled | reputation | earned | standing | random | explore |
                                # rivals (stage 5): thompson | egreedy | sophisticated | credit | scheduler | review | institution
    mr: bool = False            # Mutual Responsiveness on/off
    q: int = 2                  # MR crowding quota: neighbours already on a sector before I move off it
    gamma: float = 0.1          # MR coordination cost: share of a round's pings spent announcing
    h: int = 2                  # sweeps of a sector needed before a claim about it counts as heard
    tau: float = 0.8            # defeat a heard claim when P(my lead beats it) >= tau
    tau_d: float = 0.9          # early defeat of an unheard claim needs P(my lead beats it) >= tau_d
    window: int = 10            # rounds of claims used for a partner's track record
    defeat_on: str = "data"     # "data": defeat judged on the agent's own evidence only (echoes of claims can't
                                #   count as decisive evidence against a claim); "all": on its full beliefs
    hear_every: int = 2         # hearings at most one round in k; 2 = alternate with own-lead tests (DECIDED 2 Dec 2026)
    hear_min_conf: float = 0.0  # only claims at or above this coarse confidence are owed a hearing (0 = all)
    check_not_count: bool = False   # standing-type levels: a claim owed a hearing adds no pseudo-contacts until
                                    #   heard and undefeated (checking replaces counting)
    claim_mode: str = "decay"       # "accumulate": every claim adds pseudo-contacts every round, without bound (stage 2);
                                    # "current": only partners' current claims count (belief = data + current claims);
                                    # "decay": claims accumulate but decay by delta each round (DECIDED 2 Dec 2026)
    delta: float = 0.8              # decay per round under claim_mode="decay"
    claim_entry: str = "contacts"   # "contacts": a claim adds pseudo-contacts only; "pings": it adds pseudo-pings at the
                                    #   Prize rate (contacts and misses), a weaker reading of what a claim says
    heard_replaces: bool = True     # DECIDED 2 Dec 2026 (default on)    # hearing levels: once an agent has checked a partner's claim itself, its own
                                    #   evidence replaces the claim (the claim stops counting); applies to agreeing
                                    #   claims too, so scrutiny covers every partner owed it
    omega: float = 0.5              # verified bonus: a heard claim the agent's own data concur with keeps omega of a
                                    #   claim's normal weight (DECIDED 2 Dec 2026: concurrence adds some weight)
    count_once: bool = False        # a partner's claim adds pseudo-contacts only when new (changed lead or
                                    #   higher confidence), not every round
    mr_scope: str = "hearings"  # "hearings": MR moves only sweeps that are hearings; "all": any sweep
    random_frac: float = 0.5    # "random": share of partners owed a hearing each round (tuned to match a volume)
    explore_rate: float = 0.0   # "explore": chance, on hearing rounds, of sweeping a random non-lead sector
                                #   (matched random exploration: hearing-like volume, no claims owed anything)
    share_verdicts: bool = True # MR: a neighbour's completed hearing of a sector counts rho hearing units for me
    rho: float = 0.5
    hard_ask_cost: float = 0.0      # hard gate, shared evidence: rounds of sweeping lost per full data request (0 = free
                                    #   apart from the 0.2-sweep budget charge)
    mr_divide_data: bool = True # MR under free data sharing: divide plausible sectors (any sweep may move)
    # ---- stage 5 rival parameters (each tuned to its best, v1.5 §5) ----
    ts_temp: float = 1.0        # Thompson sampling: draw from Beta(alpha/temp, beta/temp); temp > 1 explores more
    eps_greedy: float = 0.05    # epsilon-greedy: chance each round of a random off-lead sweep
    soph_k: float = 1.0         # sophisticated updater: agreeing claims count once, with this weight multiplier
    credit_c: float = 1.0       # credit incentive: payoff = credence / (1 + neighbours on that sector last round)^c
    sched_x: float = 0.1        # scheduler: share of assignments spread uniformly (exploration)
    # ---- stage 4: split evidence (hidden profile), v1.6 §3 ----
    split: bool = False         # each agent's instrument reads only one third of the sectors (view = agent index mod 3)
    survey: tuple = ((8, 4), (2, 6), (1, 7))   # common survey (contacts, misses) on one Decoy, the Prize, Water:
                                               #   everyone sees it, and it favours the Decoy
    # ---- stage 4: settling (v1.6 §3-4) ----
    settle: str = "none"        # none | threshold | hint | harman | unanimity | hard
    s_thresh: float = 0.9       # settle when confidence in the lead (P lead beats runner-up) >= s_thresh
    hint_factor: float = 0.5    # "hint": told evidence may be distributed, the agent demands more confidence:
                                #   threshold becomes 1 - (1 - s_thresh) * hint_factor
    want_sweeps: int = 2        # Harman/hard gate: evidence on an unreadable sector counts as in hand after this many
                                #   sweeps' worth of a neighbour's pings
    # ---- map test: what the realistic updater knows about the network ----
    map_keep: float = 1.0       # share of true links the realistic updater knows about
    map_false: float = 0.0      # false links added to its map, as a share of the number of true links
    rewire_every: int = 0       # if > 0, the actual network is redrawn (same mean degree) every this many rounds;
                                #   the updater's map stays the initial network
    rewire_k: int = 8
    map_lag: int = -1           # with rewiring: the realistic updater learns the new network this many rounds after each
                                #   rewire (-1 = never; its map stays the initial network)
    overclaim_share: float = 0.0  # with claim_entry="estimate": this share of agents overclaim (their claims enter as
                                  #   pseudo-contacts, i.e. as an estimate of 1); hearers don't know who they are
    # ---- general-interest variants (stage 10) ----
    consult_scope: str = "all"    # whom a settling agent must consult about evidence it lacks (split evidence):
                                  #   "all" (inclusive: every partner positioned to hold it), "record" (only partners whose
                                  #   track record is at or above the median; others' evidence is presumed low-impact),
                                  #   "voi" (only where its own estimate puts P(the sector beats its answer) >= voi_p)
    voi_p: float = 0.1
    coverage: str = "given"       # how an agent knows which partners hold evidence it lacks: "given" (it knows who can
                                  #   observe what), "announced" (it learns from partners' announced plans; needs mr),
                                  #   "silence" (it assumes a partner holding important evidence would be claiming it)
    assert_norm: str = ""         # with claim_entry="estimate": when a claim is asserted as a conclusion (enters as
                                  #   certainty) rather than as the speaker's estimate: "free" (always), "confident"
                                  #   (once confidence >= s_thresh), "committed" (only once settled under the gate)
    live_block_all: bool = False  # closure blocked by every live disagreeing claim until tested or defeated (testimony
                                  #   as agenda-setting), not only by medium/high-confidence ones
    hear_quality: float = 1.0   # share of agents whose hearings are real checks; the rest rubber-stamp: their hearings
                                #   are marked done but the claim keeps counting at full weight
    stubborn: int = 0           # this many agents always claim the same Decoy at high confidence, whatever they find
                                #   (biased or captured teammates); they are left out of the team answer
    complementary: bool = False # E11: each agent's instrument is blurred on a different third of the sectors
                                #   (rate -> 0.5 * rate + 0.5 * 0.3), sharp on the rest
    debug: bool = False
    noisy: int = 0              # mixed reliability: this many agents have noisier instruments
    noisy_water: float = 0.30   # their Water contact rate (honest but false leads more often)


def p_beats(alpha, beta, a_idx, b_idx):
    """P(rate of sector a > rate of sector b) for each (run, agent), normal approximation to two Betas.
    a_idx, b_idx: (R, N) sector indices. Returns (R, N)."""
    m = alpha / (alpha + beta)
    v = alpha * beta / ((alpha + beta) ** 2 * (alpha + beta + 1))
    ma = np.take_along_axis(m, a_idx[..., None], 2)[..., 0]
    mb = np.take_along_axis(m, b_idx[..., None], 2)[..., 0]
    va = np.take_along_axis(v, a_idx[..., None], 2)[..., 0]
    vb = np.take_along_axis(v, b_idx[..., None], 2)[..., 0]
    z = (ma - mb) / np.sqrt(va + vb + 1e-12)
    return 0.5 * (1 + bs._erf(z / np.sqrt(2)))


def p_beats_pairs(alpha, beta, lead, claimed):
    """P(agent i's lead beats the sector claimed by neighbour j), for every (run, i, j). Returns (R, N, N)."""
    R, N = lead.shape
    m = alpha / (alpha + beta)
    v = alpha * beta / ((alpha + beta) ** 2 * (alpha + beta + 1))
    rows = np.arange(R)[:, None, None]
    ii = np.arange(N)[None, :, None]
    ml = np.take_along_axis(m, lead[..., None], 2)                 # (R, N, 1)
    vl = np.take_along_axis(v, lead[..., None], 2)
    cj = np.broadcast_to(claimed[:, None, :], (R, N, N))           # sector claimed by j, seen by i
    mc = m[rows, ii, cj]
    vc = v[rows, ii, cj]
    z = (ml - mc) / np.sqrt(vl + vc + 1e-12)
    return 0.5 * (1 + bs._erf(z / np.sqrt(2)))


def sweep_agents(target, kind, p: IParams, n_eff, water_rate, rng):
    """Like bs.sweep but with per-agent Water rates and per-agent ping counts n_eff (R, N)."""
    k = np.take_along_axis(kind, target, axis=1)
    rate = np.where(k == 2, p.theta_star, np.where(k == 1, p.theta_star - p.eps, water_rate[None, :]))
    if p.complementary:
        blur = (target // 3) == ((np.arange(target.shape[1])[None, :] + 1) % 3)
        rate = np.where(blur, 0.5 * rate + 0.15, rate)
    if p.mimic:
        m = p.theta_star - p.eps
        burst = rng.beta(m * p.mimic_conc, (1 - m) * p.mimic_conc, size=target.shape)
        rate = np.where(k == 1, burst, rate)
    return rng.binomial(n_eff, rate)


def run(A, p: IParams, R=1000, seed=0):
    rng = np.random.default_rng(seed)
    N = p.N
    eye = np.eye(N)
    off = A - eye                                                   # neighbours, not self
    # the realistic updater's map of the network: some true links dropped, some false ones added
    mrng = np.random.default_rng(seed + 991)
    iu = np.triu_indices(N, 1)
    true_e = off[iu] > 0
    keep = true_e & (mrng.random(true_e.shape) < p.map_keep)
    n_false = int(round(p.map_false * true_e.sum()))
    cand = np.where(~true_e)[0]
    add = np.zeros_like(true_e)
    if n_false > 0 and len(cand) > 0:
        add[mrng.choice(cand, min(n_false, len(cand)), replace=False)] = True
    map_off = np.zeros((N, N)); map_off[iu] = (keep | add).astype(float); map_off = map_off + map_off.T
    kind = bs.draw_layout(R, rng)
    rates = bs.mean_rates(kind, p)
    prize = np.argmax(kind == 2, axis=1)
    alpha = rng.uniform(0, p.prior_max, (R, N, S)) + 1e-6
    beta = rng.uniform(0, p.prior_max, (R, N, S)) + 1e-6
    if p.split:
        readable = (np.arange(S)[None, :] // 3) == (np.arange(N)[:, None] % 3)          # (N, S)
        d1 = np.argmax(kind == 1, axis=1)                                               # the surveyed Decoy
        sv_a = np.full((R, S), float(p.survey[2][0])); sv_b = np.full((R, S), float(p.survey[2][1]))
        sv_a[np.arange(R), d1], sv_b[np.arange(R), d1] = p.survey[0]
        sv_a[np.arange(R), prize], sv_b[np.arange(R), prize] = p.survey[1]
        decoy2 = (kind == 1) & (np.arange(S)[None, :] != d1[:, None])
        sv_a[decoy2], sv_b[decoy2] = p.survey[1]                                        # other Decoy looks like the Prize
        alpha += sv_a[:, None, :]; beta += sv_b[:, None, :]
    else:
        readable = np.ones((N, S), bool)
    own_a = np.zeros((R, N, S)); own_b = np.zeros((R, N, S))     # counts from the agent's own sweeps
    recv_a = np.zeros((R, N, S)); recv_b = np.zeros((R, N, S))   # counts obtained by asking a partner (split evidence)
    # hard gate under shared evidence: each agent's latest copy of each neighbour's own data, and when it last asked
    rep_a = np.zeros((R, N, N, S)); rep_b = np.zeros((R, N, N, S))
    asked_t = np.full((R, N, N), -1)
    busy = np.zeros((R, N))                                  # rounds of sweeping still owed to data requests
    alpha_d, beta_d = alpha.copy(), beta.copy()             # evidence from data only (no pseudo-contacts)
    pseudo_acc = np.zeros((R, N, S))                        # accumulated, decaying pseudo-contacts from claims
    pseudo_acc_b = np.zeros((R, N, S))                      # ... and pseudo-misses (claim_entry="pings")
    water_rate = np.full(N, p.theta0)
    if p.noisy:
        water_rate[rng.choice(N, p.noisy, replace=False)] = p.noisy_water

    swept = np.zeros((R, N, S))             # how many times agent i has swept sector s (hearings count sweeps)
    read = np.zeros((R, N, S))              # bounded attention: hearings given by reading a partner's data on s
    defeated = np.zeros((R, N, N), bool)    # i has defeated j's current claim
    defeat_conf = np.zeros((R, N, N))       # j's confidence when i defeated it (a rise reopens the claim)
    prev_claim = np.full((R, N), -1)
    prev_conf = np.zeros((R, N))
    rev_claim = np.full((R, N), -1); referee = np.zeros((R, N), dtype=int)
    approved = np.zeros((R, N), bool); rejected = np.zeros((R, N), bool)
    target_prev = np.full((R, N), -1)
    prev_lead = np.full((R, N), -1)
    hist = np.full((p.window, R, N), -1, dtype=np.int64)   # recent claims, for track records

    regret = np.zeros(R)
    lead_hist = np.zeros((p.T, R, N), dtype=np.int8)
    found = np.zeros(R, bool)
    stats = dict(hearing_sweeps=0.0, early_defeats=0.0, defeats=0.0, moved=0.0, distinct_sectors=0.0)
    rows = np.arange(R)

    stub = np.zeros(N, bool)
    if p.stubborn:
        stub[rng.choice(N, p.stubborn, replace=False)] = True
    stub_target = np.argmax(kind == 1, axis=1)                    # the Decoy the stubborn agents push
    settled = np.zeros((R, N), bool)
    answer = np.zeros((R, N), dtype=int)
    budget = np.zeros(R)                                     # sweeps actually made (agent-rounds) plus asks
    settle_round = np.full((R, N), p.T)
    real_check = rng.random((R, N)) < p.hear_quality
    overclaimer = rng.random((R, N)) < p.overclaim_share
    known_cover = np.zeros((R, N, S), bool)                     # coverage="announced": i has heard a neighbour plan s               # (R, i): i's hearings are real checks
    map_due = []                                                   # (round, new map) pending for the realistic updater
    for t in range(p.T):
        if p.rewire_every and t > 0 and t % p.rewire_every == 0:
            from . import graphs as _g
            A = _g.random_regular(N, p.rewire_k, seed=int(mrng.integers(1 << 30)))
            off = A - eye
            if p.map_lag >= 0:
                map_due.append((t + p.map_lag, off.copy()))
        while map_due and map_due[0][0] <= t:
            map_off = map_due.pop(0)[1]
        lead = bs.leads_of(alpha, beta, rng)
        lead = np.where(settled, answer, lead)               # a settled agent's answer is fixed
        lead_hist[t] = lead
        pconf = bs.confidence(alpha, beta, lead)
        pconf = np.where(settled, 1.0, pconf)
        conf = bs.coarse(pconf, p.conf_cuts)
        if p.stubborn:
            lead[:, stub] = stub_target[:, None]
            conf[:, stub] = 1.0
        found |= ((lead == prize[:, None]) & (pconf >= 0.5)).any(axis=1)

        # a changed claim, or a claim made with higher confidence than when it was defeated, is live again
        newclaim = (lead != prev_claim) | (conf > prev_conf + 1e-9)
        prev_conf = conf.copy()
        reopen = (lead != prev_claim)[:, None, :] | (conf[:, None, :] > defeat_conf + 1e-9)
        defeated &= ~reopen
        prev_claim = lead.copy()

        # ---- track records: share of j's recent claims that match i's current lead ----
        valid = hist >= 0
        match = (hist[:, :, None, :] == lead[None, :, :, None]) & valid[:, :, None, :]   # (W, R, i, j)
        nvalid = valid.sum(axis=0)[:, None, :]                                            # (R, 1, j)
        record = np.where(nvalid > 0, match.sum(axis=0) / np.maximum(nvalid, 1), 0.5)     # (R, i, j)

        # ---- who is owed a hearing (Directed Openness level) ----
        if p.do in ("pooled", "reputation"):
            owed = np.zeros((R, N, N), bool)
        elif p.do == "standing":
            owed = np.broadcast_to(off > 0, (R, N, N)).copy()
        elif p.do == "earned":
            rec_masked = np.where(off[None] > 0, record, np.nan)
            med = np.nanmedian(rec_masked, axis=2, keepdims=True)
            owed = (off[None] > 0) & (record > med)
        elif p.do == "random":
            owed = (off[None] > 0) & (rng.random((R, N, N)) < p.random_frac)
        elif p.do in ("explore", "thompson", "egreedy", "sophisticated", "soph_net", "credit", "scheduler"):
            owed = np.zeros((R, N, N), bool)
        elif p.do in ("review", "institution"):
            # assigned review: a new claim gets one randomly chosen neighbour as referee, who owes it a hearing
            fresh = (lead != rev_claim)
            pick = np.argmax(np.where(off[None] > 0, rng.random((R, N, N)), -1.0), axis=1)   # (R, j): referee of j
            referee = np.where(fresh, pick, referee)
            approved = np.where(fresh, False, approved)
            rejected = np.where(fresh, False, rejected)
            rev_claim = lead.copy()
            owed = np.zeros((R, N, N), bool)
            owed[rows[:, None], referee, np.arange(N)[None, :]] = True
            owed &= ~(approved | rejected)[:, None, :]
        else:
            raise ValueError(p.do)
        scrutinized = owed.copy()                                # partners whose claims this level scrutinizes
        owed &= (lead[:, None, :] != lead[:, :, None])           # agreeing with my lead needs no hearing
        owed &= ~defeated
        owed &= (conf[:, None, :] >= p.hear_min_conf - 1e-9)

        # ---- settling (stage 4) ----
        need_ask = np.zeros((R, N, S), bool)                  # sectors whose outstanding evidence an agent will seek
        if p.settle != "none":
            mean_now = alpha / (alpha + beta)
            thr = 1 - (1 - p.s_thresh) * p.hint_factor if p.settle == "hint" else p.s_thresh
            ready = pconf >= thr
            disagree = (lead[:, None, :] != lead[:, :, None]) & (off[None] > 0) & ~defeated
            block = np.zeros((R, N), bool)
            if p.settle in ("harman", "hard"):
                lead_mean = np.take_along_axis(mean_now, lead[..., None], 2)
                if p.split:
                    # outstanding evidence: a sector the agent cannot read but a neighbour can, on which the agent holds
                    # less evidence than that neighbour has gathered; high-impact if it is the lead or could overtake it
                    # reasonable anticipation: a neighbour who can read a sector the agent cannot will hold evidence
                    # on it; that evidence is outstanding until the agent has want_sweeps sweeps' worth of it
                    elig = np.broadcast_to(off[None] > 0, (R, N, N))
                    if p.consult_scope == "record":
                        rec_m = np.where(off[None] > 0, record, np.nan)
                        med_r = np.nanmedian(rec_m, axis=2, keepdims=True)
                        elig = elig & (record >= med_r)
                    nb_can = np.einsum("rij,js->ris", elig.astype(float), readable.astype(float)) > 0   # (R, N, S)
                    if p.coverage == "announced":
                        nb_can &= known_cover
                    elif p.coverage == "silence":
                        oh_lead = np.zeros((R, N, S)); np.put_along_axis(oh_lead, lead[..., None], 1.0, axis=2)
                        nb_can &= np.einsum("rij,rjs->ris", elig.astype(float), oh_lead * readable[None]) > 0
                    have = recv_a + recv_b
                    outstanding = (~readable[None]) & nb_can & (have < p.want_sweeps * p.n)
                    if p.settle == "harman":
                        # high-impact: plausible evidence could overturn the answer (upper 2-sd bound reaches the
                        # lead's expected rate), or it bears on the lead itself
                        # judged on the agent's own evidence (data, survey, replies), not on echoed claims
                        md = alpha_d / (alpha_d + beta_d)
                        sd_d = np.sqrt(alpha_d * beta_d / ((alpha_d + beta_d) ** 2 * (alpha_d + beta_d + 1)))
                        lead_md = np.take_along_axis(md, lead[..., None], 2)
                        if p.consult_scope == "voi":
                            from scipy.stats import norm as _nrm
                            sd_l = np.take_along_axis(sd_d, lead[..., None], 2)
                            pbeat = _nrm.cdf((md - lead_md) / np.sqrt(sd_d ** 2 + sd_l ** 2 + 1e-12))
                            hi = pbeat >= p.voi_p
                        else:
                            hi = (md + 2 * sd_d >= lead_md)
                        np.put_along_axis(hi, lead[..., None], True, axis=2)
                        outstanding &= hi
                    need_ask = outstanding
                    block |= outstanding.any(axis=2)
                # disagreeing live claims at medium/high confidence that are unheard also block (and become owed)
                claim_hi = disagree & ((conf[:, None, :] >= 2 / 3 - 1e-9) if (p.settle == "harman" and not p.live_block_all) else True)
                heard_now = np.take_along_axis(swept + read, np.broadcast_to(lead[:, None, :], (R, N, N)), 2) >= p.h
                pend = claim_hi & ~heard_now
                block |= pend.any(axis=2)
                owed |= pend & ready[:, :, None]
            if p.settle == "unanimity":
                block |= disagree.any(axis=2)
            if p.settle == "hard" and not p.split:
                # closure only when nothing is outstanding: every neighbour's evidence is in hand (free data: always;
                # otherwise asked for since the last hear_every rounds) and no live claim disagrees
                if p.regime != "data":
                    deg = (off > 0).sum(axis=1)                                         # (N,)
                    stale = ((asked_t < 0) | (asked_t < t - deg[None, :, None])) & (off[None] > 0)
                    block |= stale.any(axis=2)
                block |= disagree.any(axis=2)
            go_settle = ready & ~block & ~settled
            if p.settle == "hard" and p.split:
                go_settle = ~block & ~settled                  # closure by protocol: only when nothing is outstanding
            settle_round = np.where(go_settle, t, settle_round)
            answer = np.where(go_settle, lead, answer)
            settled |= go_settle

        # early defeat of unheard claims on decisive evidence; defeat of heard claims above tau
        if p.defeat_on == "data":
            pb = p_beats_pairs(alpha_d, beta_d, lead, lead)
        else:
            pb = p_beats_pairs(alpha, beta, lead, lead)              # P(my lead beats j's claim), (R, i, j)
        heard_units = swept + read
        if p.mr and p.share_verdicts:
            done = (swept + read) >= p.h                                      # (R, k, s): k has heard s
            heard_units = heard_units + p.rho * np.einsum("ik,rks->ris", off, done.astype(float))
        claim_heard = np.take_along_axis(heard_units, np.broadcast_to(lead[:, None, :], (R, N, N)), 2) >= p.h
        kill = owed & ((claim_heard & (pb >= p.tau)) | (~claim_heard & (pb >= p.tau_d)))
        stats["early_defeats"] += (kill & ~claim_heard).sum() / R
        stats["defeats"] += (kill & claim_heard).sum() / R
        defeated |= kill
        if p.do in ("review", "institution"):
            ref_oh = np.zeros((R, N, N), bool)
            ref_oh[rows[:, None], referee, np.arange(N)[None, :]] = True            # [r, referee, j]
            agree_now = (lead[rows[:, None], referee] == lead)                      # referee already leads it
            heard_by_ref = (claim_heard & ref_oh).any(axis=1)
            killed_by_ref = (kill & ref_oh).any(axis=1)
            approved |= agree_now | (heard_by_ref & ~killed_by_ref & ~rejected)
            rejected |= killed_by_ref & ~approved
        defeat_conf = np.where(kill, conf[:, None, :], defeat_conf)
        owed &= ~kill

        # unheard live sectors for each agent
        live_unheard = np.zeros((R, N, S), bool)
        oh = np.zeros((R, N, N, S), bool)
        np.put_along_axis(oh, np.broadcast_to(lead[:, None, :, None], (R, N, N, 1)), True, axis=3)
        live_unheard = (oh & owed[..., None]).any(axis=2) & (heard_units < p.h)

        # ---- preferences: unheard live sectors first (least tested first), then lead, then by posterior mean ----
        mean = alpha / (alpha + beta)
        pref = mean.copy()
        np.put_along_axis(pref, lead[..., None], 2.0, axis=2)
        if t % p.hear_every == 0:
            pref = np.where(live_unheard, 10.0 - swept * 0.01, pref)
        intent = np.argmax(pref + rng.random(pref.shape) * 1e-9, axis=2)
        if p.do == "thompson":
            draw = rng.beta(alpha / p.ts_temp, beta / p.ts_temp)
            intent = np.argmax(draw, axis=2)
        elif p.do == "egreedy":
            go = rng.random((R, N)) < p.eps_greedy
            alt = (lead + 1 + rng.integers(0, S - 1, (R, N))) % S
            intent = np.where(go, alt, intent)
        elif p.do == "credit":
            seen = np.zeros((R, N, S))
            if t > 0:
                oh_prev = np.zeros((R, N, S)); np.put_along_axis(oh_prev, target_prev[..., None], 1.0, axis=2)
                seen = np.einsum("ij,rjs->ris", off, oh_prev)                     # neighbours on s last round
            intent = np.argmax(mean / (1 + seen) ** p.credit_c + rng.random(mean.shape) * 1e-9, axis=2)
        elif p.do in ("scheduler", "institution"):
            # the authority sees every agent's lead and confidence and assigns sweeps in proportion to the tally,
            # with a share sched_x spread uniformly over all sectors
            tally = np.zeros((R, S)); np.put_along_axis(tally, lead, 0.0, axis=1)
            for s_ in range(S):
                tally[:, s_] = ((lead == s_) * conf).sum(axis=1)
            prob = (1 - p.sched_x) * tally / tally.sum(axis=1, keepdims=True) + p.sched_x / S
            cum = np.cumsum(prob, axis=1)
            u = rng.random((R, N))
            assign = (u[..., None] > cum[:, None, :]).sum(axis=2).clip(0, S - 1)
            if p.do == "institution":
                # referees' review duties take precedence over assignments
                duty = live_unheard.any(axis=2)
                intent = np.where(duty, intent, assign)
            else:
                intent = assign
        if p.do == "explore" and t % p.hear_every == 0 and p.explore_rate > 0:
            go = rng.random((R, N)) < p.explore_rate
            alt = (lead + 1 + rng.integers(0, S - 1, (R, N))) % S                # uniform over the other 8 sectors
            intent = np.where(go, alt, intent)
            stats["hearing_sweeps"] += go.sum() / R                             # counted as hearing-like volume

        if p.split:
            ok = readable[np.arange(N)[None, :], intent]
            fallback = np.argmax(np.where(readable[None], mean, -1.0) + rng.random(mean.shape) * 1e-9, axis=2)
            intent = np.where(ok, intent, fallback)
            pref = np.where(readable[None], pref, -100.0)

        # ---- Mutual Responsiveness: finalize one at a time, moving off crowded sectors ----
        target = intent.copy()
        if p.mr:
            order = np.argsort(rng.random((R, N)), axis=1)
            fin = np.full((R, N), -1)
            for k in range(N):
                a = order[:, k]                                              # (R,)
                nb = off[a]                                                  # (R, N) neighbours of a
                fin_oh = np.zeros((R, N, S))
                ok = fin >= 0
                np.put_along_axis(fin_oh, np.where(ok, fin, 0)[..., None], 1.0, axis=2)
                fin_oh *= ok[..., None]
                crowd = np.einsum("rj,rjs->rs", nb, fin_oh)                  # neighbours already on each sector
                pa = pref[rows, a]                                           # (R, S)
                divide = p.mr_divide_data and p.regime == "data"
                if p.mr_scope == "hearings" or divide:
                    # candidates: unheard live sectors and the agent's own lead; under free data with division,
                    # also the agent's three most plausible sectors. Never an arbitrary (likely empty) sector.
                    cand = live_unheard[rows, a].copy()
                    cand[rows, lead[rows, a]] = True
                    if divide:
                        top3 = np.argsort(-mean[rows, a], axis=1)[:, :3]
                        np.put_along_axis(cand, top3, True, axis=1)
                    pa = np.where(cand, pa, -50.0)
                choice = np.argmax(pa - 100.0 * (crowd >= p.q) + rng.random(pa.shape) * 1e-9, axis=1)
                all_crowded = ((crowd >= p.q) | (pa <= -50.0)).all(axis=1)
                choice = np.where(all_crowded, intent[rows, a], choice)
                if p.mr_scope == "hearings" and not divide:
                    is_hearing = live_unheard[rows, a, intent[rows, a]]
                    choice = np.where(is_hearing, choice, intent[rows, a])  # own-lead sweeps never move
                stats["moved"] += (choice != intent[rows, a]).sum() / R
                fin[rows, a] = choice
            target = fin

        # ---- sweep; Mutual Responsiveness costs gamma of the round's pings ----
        if (p.mr or p.do in ("scheduler", "institution")) and p.gamma > 0:
            ne = p.n * (1 - p.gamma)
            n_eff = np.floor(ne) + (rng.random((R, N)) < (ne - np.floor(ne)))
            n_eff = n_eff.astype(int)
        else:
            n_eff = np.full((R, N), p.n)
        n_eff = np.where(settled, 0, n_eff)
        if p.hard_ask_cost > 0:
            lose = np.minimum(busy, 1.0)                                   # share of this round spent on requests
            keep = p.n * (1 - lose)
            kept = np.floor(keep) + (rng.random((R, N)) < (keep - np.floor(keep)))
            n_eff = np.minimum(n_eff, kept.astype(int))
            busy -= lose
        budget += (~settled).sum(axis=1)
        c = sweep_agents(target, kind, p, n_eff, water_rate, rng)
        if p.coverage == "announced" and p.mr:
            oh_t = np.zeros((R, N, S)); np.put_along_axis(oh_t, target[..., None], 1.0, axis=2)
            known_cover |= np.einsum("ij,rjs->ris", off, oh_t) > 0
        tt = np.zeros((R, S)); np.put_along_axis(tt, target, 1.0, axis=1)
        stats["distinct_sectors"] += tt.sum() * N / R          # divided by N*T below -> per round
        regret += ((p.theta_star - np.take_along_axis(rates, target, axis=1)) * ~settled).sum(axis=1)
        target_prev = target.copy()
        stats["hearing_sweeps"] += np.take_along_axis(live_unheard, target[..., None], 2).sum() / R
        np.put_along_axis(swept, target[..., None], np.take_along_axis(swept, target[..., None], 2) + 1, axis=2)

        # ---- learning: own data always; neighbours by information regime ----
        onehot_t = np.zeros((R, N, S))
        np.put_along_axis(onehot_t, target[..., None], 1.0, axis=2)
        if p.regime == "data":
            W_data = np.broadcast_to(A, (R, N, N))
            W_claim = np.zeros((R, N, N))
        elif p.regime == "claims":
            W_data = np.broadcast_to(eye, (R, N, N))
            W_claim = np.broadcast_to(off, (R, N, N))
        elif p.regime == "bounded":
            # attention goes to partners whose claims are owed a hearing and unheard (standing/earned/random),
            # to the best records (reputation), or at random (pooled)
            if p.do == "reputation":
                score = record + rng.random((R, N, N)) * 1e-6
            elif p.do == "pooled":
                score = rng.random((R, N, N))
            else:
                unheard_claim = owed & ~claim_heard
                score = unheard_claim * 1.0 + rng.random((R, N, N)) * 0.5
            score = np.where(off[None] > 0, score, -1e9)
            rank = np.argsort(-score, axis=2)
            M = np.zeros((R, N, N))
            for kk in range(p.b):
                np.put_along_axis(M, rank[:, :, kk:kk + 1], 1.0, axis=2)
            M *= off[None]
            # reading j's data on the sector j swept counts toward hearing j's claim if j swept its claim
            hit_claim = (target == lead)                                       # j swept what it claims
            gives = M * hit_claim[:, None, :]
            np.add.at(read, (np.repeat(rows, N * N), np.tile(np.repeat(np.arange(N), N), R),
                             np.broadcast_to(target[:, None, :], (R, N, N)).reshape(-1)),
                      gives.reshape(-1))
            W_data = M + eye[None]
            W_claim = off[None] - M
        else:
            raise ValueError(p.regime)
        dA = np.einsum("rij,rjs->ris", W_data, onehot_t * c[..., None])
        dB = np.einsum("rij,rjs->ris", W_data, onehot_t * (n_eff - c)[..., None])
        alpha += dA; beta += dB; alpha_d += dA; beta_d += dB
        np.put_along_axis(own_a, target[..., None], np.take_along_axis(own_a, target[..., None], 2) + c[..., None], axis=2)
        np.put_along_axis(own_b, target[..., None], np.take_along_axis(own_b, target[..., None], 2) + (n_eff - c)[..., None], axis=2)
        if p.split and (t % p.hear_every == 0 or p.settle in ("harman", "hard")):
            # a hearing of a claim about a sector the agent cannot read is given by asking the partner for its own
            # contact counts on that sector (one ask per hearing round); the reply replaces any earlier reply
            # Harman-gate asks: seek outstanding high-impact evidence from a neighbour who can read the sector
            if need_ask.any():
                pick_s = np.argmax(need_ask + rng.random(need_ask.shape) * 1e-3, axis=2)        # (R, N)
                has_h = need_ask.any(axis=2) & ~settled
                rr2 = np.arange(R)[:, None].repeat(N, 1); ii2 = np.arange(N)[None, :].repeat(R, 0)
                nb_reads = readable[:, pick_s].transpose(1, 2, 0) & (off[None] > 0)          # (R, i, j): j reads i's sector
                if p.consult_scope == "record":
                    rec_m2 = np.where(off[None] > 0, record, np.nan)
                    nb_reads &= record >= np.nanmedian(rec_m2, axis=2, keepdims=True)
                pings_j = (own_a + own_b)[rr2[..., None], np.arange(N)[None, None, :], pick_s[..., None]]   # (R, i, j)
                jbest = np.argmax(np.where(nb_reads, pings_j, -1), axis=2)
                na = np.where(has_h, own_a[rr2, jbest, pick_s], recv_a[rr2, ii2, pick_s])
                nb = np.where(has_h, own_b[rr2, jbest, pick_s], recv_b[rr2, ii2, pick_s])
                da, db = na - recv_a[rr2, ii2, pick_s], nb - recv_b[rr2, ii2, pick_s]
                recv_a[rr2, ii2, pick_s] = na; recv_b[rr2, ii2, pick_s] = nb
                for arr, d in ((alpha, da), (alpha_d, da), (beta, db), (beta_d, db)):
                    arr[rr2, ii2, pick_s] += d
                read[rr2, ii2, pick_s] += np.where(has_h, p.h, 0)                            # an ask is a hearing of that sector
                budget += has_h.sum(axis=1) * 0.2                                             # an ask costs 1/5 of a sweep
                stats["asks"] = stats.get("asks", 0.0) + has_h.sum() / R
            unread_owed = owed & ~claim_heard & ~readable[None, :, :].repeat(R, 0)[np.arange(R)[:, None, None],
                          np.arange(N)[None, :, None], np.broadcast_to(lead[:, None, :], (R, N, N))]
            has = unread_owed.any(axis=2)
            j = np.argmax(unread_owed + rng.random((R, N, N)) * 1e-3, axis=2)              # which partner to ask
            sct = lead[np.arange(R)[:, None], j]                                            # the claimed sector
            ii = np.arange(N)[None, :].repeat(R, 0); rr_ = np.arange(R)[:, None].repeat(N, 1)
            na = np.where(has, own_a[rr_, j, sct], recv_a[rr_, ii, sct])
            nb = np.where(has, own_b[rr_, j, sct], recv_b[rr_, ii, sct])
            da, db = na - recv_a[rr_, ii, sct], nb - recv_b[rr_, ii, sct]
            recv_a[rr_, ii, sct] = na; recv_b[rr_, ii, sct] = nb
            for arr, d in ((alpha, da), (alpha_d, da), (beta, db), (beta_d, db)):
                arr[rr_, ii, sct] += d
            read[rr_, ii, sct] += np.where(has, p.h, 0)
            stats["asks"] = stats.get("asks", 0.0) + has.sum() / R

        if p.settle == "hard" and not p.split and p.regime != "data":
            # ask the neighbour asked least recently for its own data on every sector; the reply replaces the last one
            cand = np.where(off[None] > 0, asked_t, 10 ** 9).astype(float) + rng.random((R, N, N)) * 1e-3
            jq = np.argmin(cand, axis=2)                                                        # (R, N)
            # ask only when the request is what stands between the agent and closure: confident, a neighbour's data stale
            go_ask = ~settled & ready & stale.any(axis=2)
            rr3 = np.arange(R)[:, None].repeat(N, 1); ii3 = np.arange(N)[None, :].repeat(R, 0)
            new_a = own_a[rr3, jq]; new_b = own_b[rr3, jq]                                     # (R, N, S)
            da = np.where(go_ask[..., None], new_a - rep_a[rr3, ii3, jq], 0)
            db = np.where(go_ask[..., None], new_b - rep_b[rr3, ii3, jq], 0)
            rep_a[rr3, ii3, jq] += da; rep_b[rr3, ii3, jq] += db
            alpha += da; alpha_d += da; beta += db; beta_d += db
            asked_t[rr3, ii3, jq] = np.where(go_ask, t, asked_t[rr3, ii3, jq])
            budget += go_ask.sum(axis=1) * 0.2
            busy += go_ask * p.hard_ask_cost
            stats["asks"] = stats.get("asks", 0.0) + go_ask.sum() / R

        # claims: equal weight, or reputation-weighted
        w = W_claim * 1.0
        if p.check_not_count:
            pending = owed & ~claim_heard                     # owed a hearing and not yet heard: not counted
            w = w * ~pending
        if p.heard_replaces:
            checked = scrutinized & claim_heard & real_check[:, :, None]
            own_lead_d = np.argmax(alpha_d / (alpha_d + beta_d), axis=2)          # what i's own data favour
            concur = own_lead_d[:, :, None] == lead[:, None, :]                   # ... is j's claimed sector
            w = w * ~checked + p.omega * w * (checked & concur)
        if p.count_once:
            w = w * newclaim[:, None, :]
        if p.do in ("review", "institution"):
            w = w * approved[:, None, :]                       # a claim circulates only once its referee approves
        if p.do == "reputation":
            rr = np.where(off[None] > 0, record, 0.0)
            mean_rec = rr.sum(axis=2, keepdims=True) / np.maximum(off.sum(axis=1)[None, :, None], 1)
            w = w * np.where(mean_rec > 0, rr / np.maximum(mean_rec, 1e-9), 1.0)
        onehot_l = np.zeros((R, N, S))
        np.put_along_axis(onehot_l, lead[..., None], 1.0, axis=2)
        if p.do == "soph_net":
            # realistic sophisticated updater: it cannot see provenance, so it infers it from the network. A partner's
            # claim is discounted by how many of that partner's own neighbours claimed the same sector last round
            # (the partner may simply have copied them): weight 1 / (1 + k_j)
            prev_oh = np.zeros((R, N, S)); np.put_along_axis(prev_oh, np.where(prev_lead >= 0, prev_lead, 0)[..., None], 1.0, axis=2)
            prev_oh *= (prev_lead >= 0)[..., None]
            k = np.einsum("jm,rms->rjs", map_off, prev_oh)                                # j's neighbours (per its map)
            kj = np.take_along_axis(k, lead[..., None], 2)[..., 0]                        # ... on j's current claim
            w = w * (1.0 / (1.0 + kj))[:, None, :] * p.soph_k
            pseudo = p.kappa * np.einsum("rij,rjs->ris", w, onehot_l * conf[..., None])
        elif p.do == "sophisticated":
            # agreeing claims may be echoes of one another, so a sector claimed by several partners counts once,
            # at the highest confidence among them
            contrib = w[..., None] * (onehot_l * conf[..., None])[:, None, :, :]     # (R, i, j, S)
            pseudo = p.kappa * p.soph_k * contrib.max(axis=2)
        else:
            pseudo = p.kappa * np.einsum("rij,rjs->ris", w, onehot_l * conf[..., None])
        if p.claim_mode == "current":
            alpha = alpha_d + pseudo
            beta = beta_d.copy()
        elif p.claim_mode == "decay":
            if p.claim_entry == "estimate":
                # a claim conveys the claimer's own estimate of its lead's rate (m), as pseudo-pings at that rate
                mj = np.take_along_axis(alpha / (alpha + beta), lead[..., None], 2)[..., 0]       # (R, j)
                mj = np.where(overclaimer, 1.0, mj)                                              # overclaimers assert certainty
                if p.assert_norm == "free":
                    mj = np.ones_like(mj)
                elif p.assert_norm == "confident":
                    mj = np.where(pconf >= p.s_thresh, 1.0, mj)
                elif p.assert_norm == "committed":
                    mj = np.where(settled, 1.0, mj)
                pa = p.kappa * np.einsum("rij,rjs->ris", w, onehot_l * (conf * mj)[..., None])
                pb = p.kappa * np.einsum("rij,rjs->ris", w, onehot_l * (conf * (1 - mj))[..., None])
                if p.do == "sophisticated":
                    # counted once per sector: at the highest estimate among the neighbours claiming it
                    est = (w[..., None] * (onehot_l * mj[..., None])[:, None]).max(axis=2)        # (R, i, S)
                    pa = pseudo * est
                    pb = pseudo - pa
                pseudo_acc = p.delta * pseudo_acc + pa
                pseudo_acc_b = p.delta * pseudo_acc_b + pb
            elif p.claim_entry == "pings":
                pseudo_acc = p.delta * pseudo_acc + pseudo * p.theta_star
                pseudo_acc_b = p.delta * pseudo_acc_b + pseudo * (1 - p.theta_star)
            else:
                pseudo_acc = p.delta * pseudo_acc + pseudo
            alpha = alpha_d + pseudo_acc
            beta = beta_d + pseudo_acc_b
        else:
            alpha += pseudo

        prev_lead = lead.copy()
        hist = np.roll(hist, 1, axis=0)
        hist[0] = lead

    final_lead = bs.leads_of(alpha, beta, rng)
    final_lead = np.where(settled, answer, final_lead)
    out = bs.summarize(lead_hist, final_lead, kind, prize, regret, p)
    out["acting_share"] = (lead_hist == prize[None, :, None]).mean(axis=(0, 2))   # share of agent-rounds acting on the Prize
    out["lost_discovery"] = found & ~out["correct"]
    out["stats"] = {k: v / (N * p.T) for k, v in stats.items()}    # per agent-round
    out["budget"] = budget / (N * p.T)                                # share of the full budget used
    # time to answer: first round from which the plurality of leads is the Prize in every later round (T if never)
    counts = np.stack([(lead_hist == s_).sum(axis=2) for s_ in range(S)], axis=2)        # (T, R, S)
    plural_ok = np.argmax(counts, axis=2) == prize[None, :]                               # (T, R)
    stays = np.flip(np.cumprod(np.flip(plural_ok, 0), axis=0), 0).astype(bool)          # ok from t to the end
    out["time_to_answer"] = np.where(stays.any(axis=0), np.argmax(stays, axis=0), p.T)
    out["settled_share"] = settled.mean(axis=1)
    out["settle_round"] = settle_round.mean(axis=1)
    out["any_correct"] = (final_lead == prize[:, None]).any(axis=1)
    honest = final_lead[:, ~stub]
    cnt = np.stack([(honest == s_).sum(axis=1) for s_ in range(S)], axis=1)
    out["team_honest"] = np.argmax(cnt + rng.random(cnt.shape) * 1e-6, axis=1) == prize
    out["share_honest"] = (honest == prize[:, None]).mean(axis=1)
    if p.debug:
        out["dbg"] = dict(alpha=alpha, beta=beta, kind=kind, prize=prize, readable=readable, own=own_a + own_b,
                          recv=recv_a + recv_b, final=final_lead)
    out["share_prize_by_round"] = (lead_hist == prize[None, :, None]).mean(axis=(1, 2))
    out["share_decoy_by_round"] = np.take_along_axis(kind[None, :, :].repeat(p.T, 0), lead_hist.astype(int), 2).__eq__(1).mean(axis=(1, 2))
    return out
