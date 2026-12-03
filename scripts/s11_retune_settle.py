"""Retune every protocol with the settling norm on (shared evidence, claims as conclusions, κ 2 and 8): hearing count,
verified bonus and commitment threshold jointly for the hearing protocols; testimony weight and threshold for count-once.
Checks whether stage 10's failure of hearings at κ 8 with settling was a tuning artifact."""
import csv, itertools
from s10_common import *
GRID = {"pooled uptake": [dict(do="pooled", s_thresh=s) for s in [0.8, 0.9, 0.95, 0.99]],
        "count-once uptake": [dict(do="sophisticated", soph_k=k, s_thresh=s) for k in [0.01, 0.03, 0.1, 0.25] for s in [0.9, 0.95, 0.99]],
        "hearings (standing)": [dict(do="standing", h=h, omega=w, s_thresh=s) for h, w, s in itertools.product([1, 2, 3], [0.0, 0.5], [0.9, 0.95, 0.99])],
        "hearings + MR (shared inquiry)": [dict(do="standing", mr=True, h=h, omega=w, s_thresh=s) for h, w, s in itertools.product([1, 2, 3], [0.0, 0.5], [0.9, 0.95, 0.99])]}
def score(kw):
    return np.mean([iq.run(graphs.random_regular(15, 8, seed=900) if g == "r" else graphs.complete(15), iq.IParams(**kw), R=120, seed=901)["team_correct"].mean() for g in "rc"])
rows = []
for kappa in [2.0, 8.0]:
    base = dict(eps=0.1, n=5, T=60, kappa=kappa, delta=0.9, regime="claims", settle="harman")
    for name, grid in GRID.items():
        sc = [score(dict(base, **g)) for g in grid]
        best = grid[int(np.argmax(sc))]
        for g in ["random8", "complete"]:
            r = evalp(g, dict(base, **best), R=500)
            rows.append(dict(kappa=kappa, uptake=name, graph=g, params=str(best), **r))
        rr = [x for x in rows if x["kappa"] == kappa and x["uptake"] == name]
        print(f"[κ={kappa}] {name:32} " + "  ".join(f"{x['graph']}: team {x['team']:.2f} members {x['member']:.2f} t {x['t_med']:.0f}" for x in rr) + f"  {best}", flush=True)
w = csv.DictWriter(open("results/s11_retune_settle.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
