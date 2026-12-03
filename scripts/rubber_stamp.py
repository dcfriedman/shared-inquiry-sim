"""Rubber-stamp hearings: a share (1 - q) of agents mark hearings done but let the claim keep counting at full weight.
Claims, medium, tuned stage 5 parameters, kappa 2 and 4, random-8 (5 draws) and complete. Team correct."""
import csv, json
import numpy as np
from siq import graphs, inquiry as iq
tuned = json.load(open("results/stage5_tuning_claims_medium.json"))
rows = []
def run(g, kw):
    if g == "random8":
        o = [iq.run(graphs.random_regular(15, 8, seed=3100 + d), iq.IParams(**kw), R=80, seed=3200 + d) for d in range(5)]
        return np.concatenate([x["team_correct"] for x in o]).mean()
    return iq.run(graphs.complete(15), iq.IParams(**kw), R=400, seed=3300)["team_correct"].mean()
for kappa in [2.0, 4.0]:
    for g in ["random8", "complete"]:
        base = dict(eps=0.1, n=5, T=60, kappa=kappa, delta=0.9, b=1, regime="claims")
        ref = {nm: run(g, dict(base, do=nm, **({} if nm == "pooled" else tuned[nm]["params"]))) for nm in ["pooled", "sophisticated"]}
        for name in ["standing", "standing+MR"]:
            line = []
            for q in [1.0, 0.75, 0.5, 0.25, 0.0]:
                kw = dict(base, do="standing", hear_quality=q); kw.update(tuned[name]["params"])
                v = run(g, kw); rows.append(dict(kappa=kappa, graph=g, protocol=name, q=q, team=v, pooled=ref["pooled"], updater=ref["sophisticated"]))
                line.append(f"q{q}: {v:.2f}")
            print(f"[κ={kappa} {g:8}] {name:12} " + "  ".join(line) + f"   | pooled {ref['pooled']:.2f}, updater {ref['sophisticated']:.2f}", flush=True)
w = csv.DictWriter(open("results/rubber_stamp.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
