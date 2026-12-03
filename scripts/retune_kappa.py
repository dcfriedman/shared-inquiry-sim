"""The cascade-regime map with every protocol retuned at each kappa (same grids and procedure as stage 5: calibration seeds,
mean over random-8 and complete; then fresh seeds on the complete graph). Claims, medium."""
import csv, itertools
import numpy as np
from siq import graphs, inquiry as iq
GRID = {"pooled": [{}],
        "standing": [dict(h=h, omega=w) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
        "standing+MR": [dict(h=h, omega=w, mr=True) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
        "sophisticated": [dict(soph_k=x) for x in [0.25, 0.5, 1.0, 2.0, 4.0]]}
rows = []
for ce, ks in [("contacts", [1, 2, 4, 8, 16, 32]), ("estimate", [16, 32, 64])]:
    for k in ks:
        base = dict(eps=0.1, n=5, T=60, kappa=float(k), delta=0.9, b=1, regime="claims", claim_entry=ce)
        line = []
        for name, grid in GRID.items():
            do = name.replace("+MR", "")
            sc = [np.mean([iq.run(graphs.random_regular(15, 8, seed=900) if g == "r" else graphs.complete(15), iq.IParams(**base, do=do, **kw), R=150, seed=901)["team_correct"].mean()
                           for g in ["r", "c"]]) for kw in grid]
            best = grid[int(np.argmax(sc))]
            v = iq.run(graphs.complete(15), iq.IParams(**base, do=do, **best), R=400, seed=7501)["team_correct"].mean()
            rows.append(dict(entry=ce, kappa=k, protocol=name, team=v, params=str(best))); line.append(f"{name}: {v:.2f} {best}")
        print(f"[{ce} κ={k}] " + " | ".join(line), flush=True)
w = csv.DictWriter(open("results/retune_kappa.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
