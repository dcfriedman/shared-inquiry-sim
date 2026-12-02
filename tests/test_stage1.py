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
