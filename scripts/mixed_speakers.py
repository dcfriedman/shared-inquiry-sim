"""Mixed speakers: a share of agents overclaim (claims enter as certainty) and the rest report their estimates; hearers
don't know which. Every protocol retuned per share (one testimony weight for the updater). Claims, κ 4 and 16, complete and
random-8. Team correct."""
import csv, itertools
import numpy as np
from siq import graphs, inquiry as iq
GRID = {"pooled": [{}],
        "standing": [dict(h=h, omega=w) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
        "standing+MR": [dict(h=h, omega=w, mr=True) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
        "updater": [dict(soph_k=x) for x in [0.01, 0.03, 0.06, 0.1, 0.25, 0.5, 1.0]]}
rows = []
for kappa in [4.0, 16.0]:
    for share in [0.0, 0.2, 0.5, 1.0]:
        base = dict(eps=0.1, n=5, T=60, delta=0.9, b=1, regime="claims", kappa=kappa, claim_entry="estimate", overclaim_share=share)
        line = []
        for name, grid in GRID.items():
            do = "sophisticated" if name == "updater" else name.replace("+MR", "")
            sc = [np.mean([iq.run(graphs.random_regular(15, 8, seed=900) if g == "r" else graphs.complete(15), iq.IParams(**base, do=do, **kw), R=150, seed=901)["team_correct"].mean() for g in "rc"]) for kw in grid]
            best = grid[int(np.argmax(sc))]
            c = iq.run(graphs.complete(15), iq.IParams(**base, do=do, **best), R=400, seed=7701)["team_correct"].mean()
            r = np.concatenate([iq.run(graphs.random_regular(15, 8, seed=3100 + d), iq.IParams(**base, do=do, **best), R=80, seed=7702 + d)["team_correct"] for d in range(5)]).mean()
            rows.append(dict(kappa=kappa, overclaim_share=share, protocol=name, complete=c, random8=r, params=str(best)))
            line.append(f"{name}: {r:.2f}/{c:.2f}")
        print(f"[κ={kappa} overclaimers {share}] " + " | ".join(line), flush=True)
w = csv.DictWriter(open("results/mixed_speakers.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
