"""H7 arms: settling rules under shared evidence (free data, claims) and split evidence; a 6-agent team so that
pass@n of isolated agents is a real bar (level 3)."""
import csv
import numpy as np
from siq import graphs, inquiry as iq
SV = ((6, 5), (2, 4), (1, 5))   # medium survey
rows = []
def go(label, A, N, **kw):
    out = {}
    for do in ["pooled", "standing", "sophisticated"]:
        for rule in ["threshold", "unanimity", "harman", "hard"]:
            o = iq.run(A, iq.IParams(N=N, eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, do=do, settle=rule, **kw), R=400, seed=6001)
            rows.append(dict(arm=label, protocol=do, rule=rule, team=o["team_correct"].mean(), budget=o["budget"].mean(),
                             per_budget=o["team_correct"].mean() / max(o["budget"].mean(), 1e-9)))
    iso = iq.run(graphs.empty(N), iq.IParams(N=N, eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, **kw), R=1000, seed=6000)
    print(f"\n== {label}: isolated one {iso['final_share_prize'].mean():.2f} vote {iso['team_correct'].mean():.2f} pass@{N} {iso['any_correct'].mean():.2f}")
    for do in ["pooled", "standing", "sophisticated"]:
        print(f"   {do:13} " + "  ".join(f"{r['rule']}:{r['team']:.2f}/{r['budget']:.2f}" for r in rows if r['arm'] == label and r['protocol'] == do))
go("shared evidence, free data, 15 agents, complete", graphs.complete(15), 15, regime="data")
go("shared evidence, claims, 15 agents, complete", graphs.complete(15), 15, regime="claims")
go("split evidence, claims, 15 agents, random8", graphs.random_regular(15, 8, seed=100), 15, regime="claims", split=True, survey=SV)
go("split evidence, claims, 6 agents, complete", graphs.complete(6), 6, regime="claims", split=True, survey=SV)
w = csv.DictWriter(open("results/h7_arms.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
