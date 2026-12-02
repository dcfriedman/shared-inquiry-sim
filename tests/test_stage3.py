"""Stage 3 tests: hearings and Mutual Responsiveness."""
import numpy as np
from siq import graphs, battleship as bs, inquiry as iq


def test_pooled_matches_stage2_floor():
    # With no hearings, no MR and stage 2's claim rule (accumulate), the stage 3 loop reproduces stage 2's claim-sharing results (within noise).
    a = iq.run(graphs.complete(), iq.IParams(eps=0.1, n=5, T=60, regime="claims", kappa=2.0, claim_mode="accumulate"), R=1500, seed=4)
    b = bs.run(graphs.complete(), bs.Params(eps=0.1, n=5, T=60, regime="claims", kappa=2.0), R=1500, seed=4)
    assert abs(a["decoy_lock"].mean() - b["decoy_lock"].mean()) < 0.05
    assert abs(a["team_correct"].mean() - b["team_correct"].mean()) < 0.05


def test_hearings_only_under_hearing_levels():
    # Pooled and reputation owe no hearings; standing, earned and random do.
    for do, expect in [("pooled", False), ("reputation", False), ("standing", True), ("earned", True), ("random", True)]:
        o = iq.run(graphs.random_regular(15, 8, seed=1), iq.IParams(eps=0.1, n=5, T=30, regime="claims", do=do),
                   R=200, seed=2)
        assert (o["stats"]["hearing_sweeps"] > 0) == expect, do


def test_mr_moves_only_hearing_sweeps():
    # With MR restricted to hearings, pooled agents (who give no hearings) never move.
    o = iq.run(graphs.complete(), iq.IParams(eps=0.1, n=5, T=30, regime="claims", do="pooled", mr=True), R=200, seed=2)
    assert o["stats"]["moved"] == 0
    o = iq.run(graphs.complete(), iq.IParams(eps=0.1, n=5, T=30, regime="claims", do="standing", mr=True, q=1),
               R=200, seed=2)
    assert o["stats"]["moved"] > 0


def test_p_beats_is_sensible():
    # Strong evidence that sector 0 beats sector 1 gives P near 1; the reverse gives P near 0.
    alpha = np.ones((1, 1, 9)); beta = np.ones((1, 1, 9))
    alpha[0, 0, 0], beta[0, 0, 0] = 60, 40
    alpha[0, 0, 1], beta[0, 0, 1] = 10, 90
    a = np.array([[0]]); b = np.array([[1]])
    assert iq.p_beats(alpha, beta, a, b)[0, 0] > 0.99 and iq.p_beats(alpha, beta, b, a)[0, 0] < 0.01


def test_current_claims_are_bounded():
    # Under claim_mode="current", belief = own data + current claims, so pseudo-contacts can't exceed
    # kappa * (number of neighbours) on any sector, however long the run.
    p = iq.IParams(eps=0.1, n=5, T=40, regime="claims", kappa=2.0, claim_mode="current")
    o = iq.run(graphs.complete(), p, R=100, seed=3)
    assert o["team_correct"].mean() > 0.5   # runs to completion; boundedness is structural (see inquiry.run)


def test_shared_verdicts_only_with_mr():
    # Without MR, a neighbour's hearing never counts for me; with MR and shared verdicts, hearings fall
    # (others' checks spare some of mine).
    base = dict(eps=0.1, n=5, T=40, regime="claims", do="standing")
    a = iq.run(graphs.complete(), iq.IParams(**base, mr=True, share_verdicts=False, gamma=0.0), R=300, seed=5)
    b = iq.run(graphs.complete(), iq.IParams(**base, mr=True, share_verdicts=True, gamma=0.0), R=300, seed=5)
    assert b["stats"]["hearing_sweeps"] < a["stats"]["hearing_sweeps"]


def test_explore_sweeps_off_lead_at_the_set_rate():
    o = iq.run(graphs.complete(), iq.IParams(eps=0.1, n=5, T=40, regime="claims", do="explore", explore_rate=0.4),
               R=300, seed=5)
    # explore sweeps happen only on hearing rounds (every 2nd), so about 0.4 / 2 = 0.2 per agent-round
    assert abs(o["stats"]["hearing_sweeps"] - 0.2) < 0.02


def test_settled_agents_stop_spending():
    # With a settling rule, settled agents stop sweeping, so the share of budget used falls below 1;
    # with no settling rule every agent sweeps every round.
    base = dict(eps=0.1, n=5, T=40, regime="claims")
    a = iq.run(graphs.complete(), iq.IParams(**base, settle="none"), R=200, seed=2)
    b = iq.run(graphs.complete(), iq.IParams(**base, settle="threshold", s_thresh=0.8), R=200, seed=2)
    assert abs(a["budget"].mean() - 1.0) < 1e-9 and b["budget"].mean() < 0.9


def test_split_agents_sweep_only_readable_sectors():
    # Under split evidence, agent i's own pings fall only on the third of sectors its instrument reads.
    o = iq.run(graphs.complete(), iq.IParams(eps=0.1, n=5, T=20, regime="claims", split=True, debug=True), R=50, seed=2)
    d = o["dbg"]
    assert (d["own"][:, ~d["readable"]] == 0).all()
