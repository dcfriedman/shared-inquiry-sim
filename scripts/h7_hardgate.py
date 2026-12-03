"""H7 under shared evidence with the corrected hard gate (closure only once every neighbour's evidence is in hand and no
live claim disagrees). Team correct / budget used (share of max) / median round of settling."""
import csv
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for regime in ["data", "claims"]:
    for g in ["random8", "complete"]:
        A = graphs.GRAPHS[g](15, seed=100) if g.startswith("random") else graphs.complete(15)
        for do in ["pooled", "standing", "sophisticated"]:
            line = []
            for rule in ["threshold", "harman", "hard"]:
                o = iq.run(A, iq.IParams(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, do=do, settle=rule, regime=regime), R=400, seed=6101)
                sr = o["settle_round"] if "settle_round" in o else None
                rows.append(dict(regime=regime, graph=g, protocol=do, rule=rule, team=o["team_correct"].mean(), budget=o["budget"].mean()))
                line.append(f"{rule}: {o['team_correct'].mean():.2f}/{o['budget'].mean():.2f}")
            print(f"[{regime:6} {g:8}] {do:13} " + "  ".join(line), flush=True)
w = csv.DictWriter(open("results/h7_hardgate.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
