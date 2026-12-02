"""Stage 3 grid: Directed Openness level x Mutual Responsiveness x graph, by regime, reliability and difficulty.
Claim model and hearing rules as decided 2 Dec 2026 (decay 0.9, kappa 2, own check replaces claim with verified bonus
0.5, hearings every other round). Usage: stage3_grid.py REGIME LEVEL  (REGIME in claims, bounded, data)."""
import sys, csv, time, itertools
import numpy as np
from siq import graphs, inquiry as iq

regime, level = sys.argv[1], sys.argv[2]
EPS_N = {"medium": (0.10, 5), "hard": (0.05, 10)}[level]
G = ["cycle", "random4", "teams", "random8", "complete"]
DO = ["pooled", "reputation", "earned", "random", "standing"] if regime != "data" else ["pooled", "standing"]
REL = [0, 5] if regime != "data" else [0]
R, DRAWS = 500, 5
base = dict(eps=EPS_N[0], n=EPS_N[1], T=60, regime=regime, kappa=2.0, delta=0.9, b=1)


def run_graph(g, p, seed):
    if g.startswith("random"):
        outs = [iq.run(graphs.GRAPHS[g](15, seed=100 + d), p, R=R // DRAWS, seed=seed + d) for d in range(DRAWS)]
        res = {k: np.concatenate([o[k] for o in outs]) for k in ["team_correct", "decoy_lock", "correct", "regret", "final_share_prize", "lost_discovery", "diversity"]}
        res["stats"] = {k: np.mean([o["stats"][k] for o in outs]) for k in outs[0]["stats"]}
        return res
    return iq.run(graphs.GRAPHS[g](15), p, R=R, seed=seed)


rows, t0 = [], time.time()
for noisy in REL:
    iso = iq.run(graphs.empty(), iq.IParams(**base, noisy=noisy), R=2000, seed=5)
    ref = dict(V1=iso["final_share_prize"].mean(), Vn=iso["team_correct"].mean())
    for do, mr, g in itertools.product(DO, [False, True], G):
        o = run_graph(g, iq.IParams(**base, do=do, mr=mr, noisy=noisy), seed=41)
        rows.append(dict(regime=regime, level=level, reliability="mixed" if noisy else "equal", do=do, mr=mr, graph=g,
                         team=o["team_correct"].mean(), lock=o["decoy_lock"].mean(), consensus=o["correct"].mean(),
                         regret=o["regret"].mean(), share=o["final_share_prize"].mean(), diversity=o["diversity"].mean(),
                         lost=o["lost_discovery"].mean(), iso_vote=ref["Vn"], iso_one=ref["V1"],
                         **{f"s_{k}": v for k, v in o["stats"].items()}))
out = f"results/stage3_{regime}_{level}.csv"
w = csv.DictWriter(open(out, "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{out}: {len(rows)} cells, {time.time()-t0:.0f}s")
