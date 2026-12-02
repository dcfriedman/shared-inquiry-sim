"""Stage 5 tuning parity: every protocol's free parameters are tuned on calibration seeds (900+), by the same grid-search
procedure, to maximize mean team-answer accuracy over random4, random8 and complete. Usage: stage5_tune.py REGIME LEVEL."""
import sys, json, time, itertools
import numpy as np
from siq import graphs, inquiry as iq

regime, level = sys.argv[1], sys.argv[2]
EPS_N = {"medium": (0.10, 5), "hard": (0.05, 10)}[level]
base = dict(eps=EPS_N[0], n=EPS_N[1], T=60, regime=regime, kappa=2.0, delta=0.9, b=1)
TG = ["random4", "random8", "complete"]
GRID = {
    "standing": [dict(h=h, omega=w) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
    "standing+MR": [dict(h=h, omega=w, mr=True) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
    "thompson": [dict(ts_temp=x) for x in [0.5, 1, 2, 4, 8]],
    "egreedy": [dict(eps_greedy=x) for x in [0.02, 0.05, 0.1, 0.2, 0.3]],
    "sophisticated": [dict(soph_k=x) for x in [0.25, 0.5, 1.0, 2.0, 4.0]],
    "credit": [dict(credit_c=x) for x in [0.1, 0.25, 0.5, 1.0, 2.0]],
    "scheduler": [dict(sched_x=x) for x in [0.0, 0.1, 0.3, 0.5, 0.8]],
    "review": [dict()],
    "institution": [dict(sched_x=x) for x in [0.0, 0.1, 0.3, 0.5, 0.8]],
}
best, t0 = {}, time.time()
for name, grid in GRID.items():
    do = name.replace("+MR", "")
    scores = []
    for kw in grid:
        sc = np.mean([iq.run(graphs.GRAPHS[g](15, seed=900), iq.IParams(**base, do=do, **kw), R=300, seed=901)["team_correct"].mean() for g in TG])
        scores.append(sc)
    i = int(np.argmax(scores))
    best[name] = dict(params=grid[i], score=round(float(scores[i]), 4), all=[round(float(x), 3) for x in scores])
    print(f"{name:14} best {grid[i]} -> {scores[i]:.3f}   grid: {' '.join(f'{x:.2f}' for x in scores)}")
json.dump(best, open(f"results/stage5_tuning_{regime}_{level}.json", "w"), indent=1)
print(f"{time.time()-t0:.0f}s")
