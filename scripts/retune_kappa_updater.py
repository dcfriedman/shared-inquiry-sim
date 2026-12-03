"""Fairness fix for retune_kappa.py: the idealized updater's best weight sat at the grid's lower edge (0.25), so its grid
is extended downward. Same procedure."""
import csv
import numpy as np
from siq import graphs, inquiry as iq
grid = [dict(soph_k=x) for x in [0.01, 0.03, 0.06, 0.1, 0.18, 0.25]]
rows = []
for ce, ks in [("contacts", [1, 2, 4, 8, 16, 32]), ("estimate", [16, 32, 64])]:
    for k in ks:
        base = dict(eps=0.1, n=5, T=60, kappa=float(k), delta=0.9, b=1, regime="claims", claim_entry=ce, do="sophisticated")
        sc = [np.mean([iq.run(graphs.random_regular(15, 8, seed=900) if g == "r" else graphs.complete(15), iq.IParams(**base, **kw), R=150, seed=901)["team_correct"].mean() for g in ["r", "c"]]) for kw in grid]
        best = grid[int(np.argmax(sc))]
        v = iq.run(graphs.complete(15), iq.IParams(**base, **best), R=400, seed=7501)["team_correct"].mean()
        rows.append(dict(entry=ce, kappa=k, protocol="sophisticated (extended grid)", team=v, params=str(best)))
        print(f"[{ce} κ={k}] updater {v:.2f} {best}", flush=True)
w = csv.DictWriter(open("results/retune_kappa_updater.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
