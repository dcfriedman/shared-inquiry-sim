"""Stage 3 calibration of the claim model (decay delta, weight kappa) under pooled uptake.
Target: a real cascade problem on dense graphs (complete-graph Decoy lock-in roughly 0.2-0.4 at the medium level)
that is absent on the cycle, as in stage 2."""
import csv, time, itertools
import numpy as np
from siq import graphs, inquiry as iq
rows, t0 = [], time.time()
for (dn, eps, n), delta, kappa in itertools.product([("medium", 0.1, 5), ("hard", 0.05, 10)], [0.5, 0.8, 0.9, 0.95], [1.0, 2.0, 4.0]):
    for g in ["cycle", "random8", "complete"]:
        o = iq.run(graphs.GRAPHS[g](15, seed=100), iq.IParams(eps=eps, n=n, T=60, regime="claims", do="pooled",
                   claim_mode="decay", delta=delta, kappa=kappa), R=600, seed=9)
        rows.append(dict(level=dn, delta=delta, kappa=kappa, graph=g, team=o["team_correct"].mean(), lock=o["decoy_lock"].mean()))
w = csv.DictWriter(open("results/stage3_calibration.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{time.time()-t0:.0f}s   team (lock-in) on cycle / random8 / complete")
for dn in ["medium", "hard"]:
    for delta, kappa in itertools.product([0.5, 0.8, 0.9, 0.95], [1.0, 2.0, 4.0]):
        r = {x["graph"]: x for x in rows if x["level"] == dn and x["delta"] == delta and x["kappa"] == kappa}
        print(f"{dn:6} delta={delta:<4} kappa={kappa:<3}  " + "  ".join(f"{r[g]['team']:.2f}({r[g]['lock']:.2f})" for g in ["cycle", "random8", "complete"]))
