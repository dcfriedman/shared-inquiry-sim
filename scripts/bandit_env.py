"""Second environment: the main comparison in Zollman's two-armed bandit (both arms unknown), claim sharing.
Protocol parameters tuned on calibration seeds by the same grid search; fresh seeds; cycle, random-8 (5 draws), complete."""
import csv, itertools
import numpy as np
from siq import graphs
from siq import bandit_inquiry as bi
GRIDS = {"pooled": [{}], "standing": [dict(h=h, omega=w) for h, w in itertools.product([1, 2, 4], [0.0, 0.5, 1.0])],
         "sophisticated": [dict(soph_k=x) for x in [0.25, 0.5, 1, 2]], "data": [{}]}
rows = []
for eps, n in [(0.05, 10), (0.02, 10), (0.05, 2)]:
    iso = bi.run(graphs.empty(15), bi.BIParams(eps=eps, n=n, protocol="data"), R=1000, seed=1)
    for pname, grid in GRIDS.items():
        sc = [np.mean([bi.run(graphs.GRAPHS[g](15, seed=900), bi.BIParams(eps=eps, n=n, protocol=pname, **kw), R=200, seed=901)["team_correct"].mean() for g in ["random8", "complete"]]) for kw in grid]
        best = grid[int(np.argmax(sc))]
        for g in ["cycle", "random8", "complete"]:
            if g == "random8":
                tc = np.concatenate([bi.run(graphs.random_regular(15, 8, seed=8000 + d), bi.BIParams(eps=eps, n=n, protocol=pname, **best), R=120, seed=9700 + d)["team_correct"] for d in range(5)])
            else:
                tc = bi.run(graphs.GRAPHS[g](15), bi.BIParams(eps=eps, n=n, protocol=pname, **best), R=600, seed=9800)["team_correct"]
            rows.append(dict(eps=eps, n=n, protocol=pname, graph=g, team=tc.mean(), params=str(best), iso_vote=iso["team_correct"].mean()))
    print(f"\n[eps {eps}, {n} trials] isolated vote {iso['team_correct'].mean():.2f}")
    for pname in GRIDS:
        rr = {r["graph"]: r for r in rows if r["eps"] == eps and r["n"] == n and r["protocol"] == pname}
        print(f"   {pname:14} cycle {rr['cycle']['team']:.2f}  random8 {rr['random8']['team']:.2f}  complete {rr['complete']['team']:.2f}   {rr['complete']['params']}")
w = csv.DictWriter(open("results/bandit_env.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
