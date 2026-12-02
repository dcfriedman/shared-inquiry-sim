"""Stage 1 check, Battleship with free data sharing: is there a density penalty, and where?"""
import time, itertools, csv, sys
import numpy as np
from siq import graphs, battleship as bs

G = ["empty", "cycle", "random4", "teams", "random8", "complete"]
EPS = [0.05, 0.10, 0.20]
NS = [5, 10, 20]
T = int(sys.argv[1]) if len(sys.argv) > 1 else 60
R = 1000
rows = []
t0 = time.time()
for mimic, eps, n in itertools.product([False, True], EPS, NS):
    for g in G:
        A = graphs.GRAPHS[g](15, seed=7)
        out = bs.run(A, bs.Params(eps=eps, n=n, T=T, mimic=mimic), R=R, seed=21)
        rows.append(dict(decoys="mimic" if mimic else "honest", eps=eps, n=n, graph=g, T=T,
                         correct=out["correct"].mean(), decoy_lock=out["decoy_lock"].mean(),
                         share_prize=out["final_share_prize"].mean(), regret=out["regret"].mean(),
                         diversity=out["diversity"].mean(), lost=out["lost_discovery"].mean()))
with open(f"results/stage1_battleship_T{T}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{time.time()-t0:.0f}s   (correct consensus | decoy lock-in), T={T}")
for mimic, eps, n in itertools.product(["honest", "mimic"], EPS, NS):
    r = {x["graph"]: x for x in rows if x["decoys"] == mimic and x["eps"] == eps and x["n"] == n}
    flag = "  DENSITY PENALTY" if r["cycle"]["correct"] > r["complete"]["correct"] + 0.02 else ""
    print(f"{mimic:6} eps={eps:<4} n={n:<2} " +
          " ".join(f"{g}:{r[g]['correct']:.2f}|{r[g]['decoy_lock']:.2f}" for g in G) + flag)
