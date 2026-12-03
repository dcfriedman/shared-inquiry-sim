"""Sensitivity of H7 (shared evidence) to the cost of the hard gate's full data request: rounds of own sweeping lost per
request. Team correct / budget / median settle round. Threshold and Harman gate for reference."""
import csv
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for g in ["random8", "complete"]:
    A = graphs.GRAPHS[g](15, seed=100) if g.startswith("random") else graphs.complete(15)
    for do in ["pooled", "standing", "sophisticated"]:
        line = []
        for rule, cost in [("threshold", 0), ("harman", 0), ("hard", 0), ("hard", 0.5), ("hard", 1), ("hard", 2), ("hard", 4)]:
            o = iq.run(A, iq.IParams(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, do=do, settle=rule, regime="claims", hard_ask_cost=cost), R=400, seed=6201)
            sr = np.where(o["settle_round"] >= 0, o["settle_round"], 60) if "settle_round" in o else np.array([np.nan])
            rows.append(dict(graph=g, protocol=do, rule=rule, cost=cost, team=o["team_correct"].mean(), budget=o["budget"].mean(), settle_med=float(np.median(sr))))
            line.append(f"{rule}{'' if rule != 'hard' else '@'+str(cost)}: {o['team_correct'].mean():.2f}/{o['budget'].mean():.2f}")
        print(f"[claims {g:8}] {do:13} " + "  ".join(line), flush=True)
w = csv.DictWriter(open("results/hardgate_cost.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
