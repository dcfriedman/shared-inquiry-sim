"""Stage 1 tests. Each test states, in plain English, the rule it checks."""
import numpy as np
from siq import graphs, battleship as bs, bandit as bd


def test_graph_degrees():
    # Mean degrees match the design table: cycle 2, random 4 and 8, complete 14, teams 4.4, empty 0.
    want = {"empty": 0, "cycle": 2, "random4": 4, "random8": 8, "complete": 14, "teams": 4.4}
    for name, f in graphs.GRAPHS.items():
        A = f(15, seed=1)
        assert np.allclose(np.diag(A), 1), "every agent sees its own results"
        assert np.allclose(A, A.T), "links are two-way"
        assert abs(graphs.mean_degree(A) - want[name]) < 1e-9, name


def test_layout_has_one_prize_two_decoys():
    kind = bs.draw_layout(5000, np.random.default_rng(0))
    assert ((kind == 2).sum(1) == 1).all() and ((kind == 1).sum(1) == 2).all()
    # every sector is equally likely to hold the Prize
    freq = np.bincount(np.argmax(kind == 2, 1), minlength=9) / 5000
    assert np.allclose(freq, 1 / 9, atol=0.02)


def test_sweep_rates():
    # Average contacts per ping equal the sector's rate: Prize 0.5, Decoy 0.4, Water 0.1 (eps = 0.1).
    p = bs.Params(eps=0.1, n=10)
    rng = np.random.default_rng(1)
    R = 20000
    for k, rate in [(2, 0.5), (1, 0.4), (0, 0.1)]:
        kind = np.full((R, 9), k, dtype=np.int8)
        c = bs.sweep(np.zeros((R, 15), dtype=int), kind, p, rng)
        assert abs(c.mean() / p.n - rate) < 0.005
    # Mimic Decoys have the same mean but are much more variable (bursts).
    pm = bs.Params(eps=0.1, n=10, mimic=True)
    kind = np.full((R, 9), 1, dtype=np.int8)
    cm = bs.sweep(np.zeros((R, 15), dtype=int), kind, pm, rng)
    ch = bs.sweep(np.zeros((R, 15), dtype=int), kind, p, rng)
    assert abs(cm.mean() / 10 - 0.4) < 0.01 and cm.var() > 2 * ch.var()


def test_data_sharing_worked_example():
    # Three agents on a line 0-1-2. Agent 0 sweeps sector 4 and gets 3 contacts of 10;
    # agent 1 sweeps sector 4 and gets 5; agent 2 sweeps sector 7 and gets 1.
    # Agent 0 sees itself and 1: +8 contacts, +12 misses on sector 4, nothing on 7.
    # Agent 1 sees everyone: +8/+12 on sector 4 and +1/+9 on sector 7.
    # Agent 2 sees 1 and itself: +5/+5 on sector 4 and +1/+9 on sector 7.
    A = np.array([[1, 1, 0], [1, 1, 1], [0, 1, 1]], dtype=float)
    alpha = np.zeros((1, 3, 9)); beta = np.zeros((1, 3, 9))
    lead = np.array([[4, 4, 7]]); c = np.array([[3, 5, 1]])
    bs.share_update(alpha, beta, A, lead, c, 10)
    assert alpha[0, 0, 4] == 8 and beta[0, 0, 4] == 12 and alpha[0, 0, 7] == 0
    assert alpha[0, 1, 4] == 8 and alpha[0, 1, 7] == 1 and beta[0, 1, 7] == 9
    assert alpha[0, 2, 4] == 5 and beta[0, 2, 4] == 5 and alpha[0, 2, 7] == 1


def test_isolated_agents_learn_alone():
    # On the empty graph an agent's counts grow by exactly n per round (its own sweep only).
    p = bs.Params(T=1)
    rng = np.random.default_rng(0)
    alpha = np.zeros((2, 15, 9)); beta = np.zeros((2, 15, 9))
    lead = rng.integers(0, 9, (2, 15)); c = rng.integers(0, 11, (2, 15))
    bs.share_update(alpha, beta, graphs.empty(), lead, c, 10)
    assert np.allclose((alpha + beta).sum(axis=2), 10)


def test_easy_problem_is_solved():
    # With a big gap and many pings, a connected community finds the Prize almost always.
    out = bs.run(graphs.complete(), bs.Params(eps=0.3, n=50, T=60), R=400, seed=3)
    assert out["correct"].mean() > 0.9


def test_bandit_absorbing_state():
    # If nobody's expectation for the better arm B exceeds 0.5, nobody tries B, so the run is stuck.
    out = bd.run(graphs.complete(), bd.BParams(eps=0.2, n=50, T=300), R=500, seed=0)
    assert ((out["correct"]) | (out["stuck_on_worse"])).mean() > 0.95


# ---------------- stage 2 ----------------

def test_claims_worked_example():
    # Line 0-1-2. Agent 1 claims sector 4 at high confidence (1.0), agent 2 claims sector 7 at low (1/3).
    # With kappa = 2: agent 0 hears only agent 1 -> +2 pseudo-contacts on sector 4, nothing on 7.
    # Agent 1 hears 0 and 2 -> +2/3 on sector 7 from agent 2 (plus whatever agent 0 claimed).
    # No claim ever adds misses: claims carry no data.
    A = np.array([[1, 1, 0], [1, 1, 1], [0, 1, 1]], dtype=float)
    off = (A - np.eye(3))[None]
    alpha = np.zeros((1, 3, 9))
    lead = np.array([[0, 4, 7]]); conf = np.array([[1 / 3, 1.0, 1 / 3]])
    bs.claim_update(alpha, off, lead, conf, kappa=2.0)
    assert np.isclose(alpha[0, 0, 4], 2.0) and alpha[0, 0, 7] == 0
    assert np.isclose(alpha[0, 1, 7], 2 / 3) and np.isclose(alpha[0, 1, 0], 2 / 3)
    assert np.isclose(alpha[0, 2, 4], 2.0)


def test_claim_regime_never_reads_neighbours_data():
    # Under claim sharing an agent's misses come only from its own sweep (n - c), and its contacts are
    # its own c plus one pseudo-contact per neighbour claim (kappa = 1, confidence 1, complete graph: 14).
    rng = np.random.default_rng(0)
    alpha = np.zeros((2, 15, 9)); beta = np.zeros((2, 15, 9))
    lead = rng.integers(0, 9, (2, 15)); c = rng.integers(0, 11, (2, 15))
    bs.share_update(alpha, beta, np.eye(15), lead, c, 10)
    off = np.broadcast_to((graphs.complete() - np.eye(15))[None], (2, 15, 15))
    bs.claim_update(alpha, off, lead, np.ones((2, 15)), 1.0)
    assert np.allclose(beta.sum(axis=2), 10 - c)
    assert np.allclose(alpha.sum(axis=2), c + 14)


def test_bounded_attention_reads_at_most_b_neighbours():
    rng = np.random.default_rng(0)
    for g in ["cycle", "random8", "complete"]:
        A = graphs.GRAPHS[g](15, seed=3)
        M = bs.attention_mask(A, 200, 2, rng)
        assert (M.sum(axis=2) <= 2).all(), "never more than b"
        assert (M <= (A - np.eye(15))[None]).all(), "only neighbours, never itself"
        assert np.allclose(M.sum(axis=2), np.minimum(2, (A - np.eye(15)).sum(1))[None])


def test_confidence_orders_sensibly():
    # A lead backed by lots of data with a clear gap gets high confidence; a thin, close lead gets low.
    alpha = np.ones((1, 2, 9)); beta = np.ones((1, 2, 9)) * 9      # all sectors look like water
    alpha[0, 0, 3], beta[0, 0, 3] = 50, 50                           # agent 0: strong evidence for 3
    alpha[0, 1, 3], beta[0, 1, 3] = 1.3, 8.7                         # agent 1: barely ahead
    lead = np.array([[3, 3]])
    pc = bs.confidence(alpha, beta, lead)
    assert pc[0, 0] > 0.99 and pc[0, 1] < 0.6
