"""Stage 1 check, bandit: does the Zollman effect appear? (cycle beats complete in the hard regime)"""
import time, itertools, csv
import numpy as np
from siq import graphs, bandit as bd

G = ["empty", "cycle", "random4", "teams", "random8", "complete"]
EPS = [0.001, 0.005, 0.01, 0.025, 0.05, 0.1]
NS = [1, 10, 50]
R = 2000
rows = []
t0 = time.time()
for eps, n in itertools.product(EPS, NS):
    for g in G:
        A = graphs.GRAPHS[g](15, seed=7)
        out = bd.run(A, bd.BParams(eps=eps, n=n, T=1000), R=R, seed=11)
        rows.append(dict(eps=eps, n=n, graph=g, correct=out["correct"].mean(),
                         stuck=out["stuck_on_worse"].mean()))
with open("results/stage1_bandit.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{time.time()-t0:.0f}s")
for eps, n in itertools.product(EPS, NS):
    r = {x["graph"]: x["correct"] for x in rows if x["eps"] == eps and x["n"] == n}
    print(f"eps={eps:<6} n={n:<3} " + "  ".join(f"{g}:{r[g]:.3f}" for g in G),
          "  ZOLLMAN" if r["cycle"] > r["complete"] + 0.02 else "")
