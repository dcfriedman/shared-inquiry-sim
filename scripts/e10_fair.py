"""E10, fairer version: systematic instrument error. Half the sweeps of one Decoy are degraded (contact rate 0.4 -> 0.7), so
uncorrected results make it look better than the Prize (0.55 vs 0.50 on average). The sweeper's flag about its instrument is
right with probability flag_acc. Floor agents. Currencies: claims; raw results; raw results + the sweeper's flag (a reason
bearing on how much the result shows); raw results with the true status public (oracle). Does the density penalty track what
flows along edges?"""
import csv
import numpy as np
from siq import graphs, battleship as bs
rows = []
G = ["cycle", "random4", "random8", "complete"]
def run(g, **kw):
    if g.startswith("random"):
        outs = [bs.run(graphs.GRAPHS[g](15, seed=7300 + d), bs.Params(**kw), R=150, seed=9800 + d) for d in range(4)]
        return {k: np.concatenate([o[k] for o in outs]) for k in ["correct", "decoy_lock", "team_correct"]}
    return bs.run(graphs.GRAPHS[g](15), bs.Params(**kw), R=600, seed=9801)
for level, (eps, n) in [("medium", (0.1, 5)), ("hard", (0.05, 10))]:
    for acc in [0.8, 0.95]:
        for cur in ["claims", "data", "data_flag", "data_oracle"]:
            if cur in ("claims", "data", "data_oracle") and acc != 0.8:
                continue                      # these don't use the flag for neighbours' data; run once
            for g in G:
                o = run(g, eps=eps, n=n, T=60, kappa=2.0, degrade_p=0.5, degrade_boost=0.3, degrade_target="decoy", flag_acc=acc, currency=cur)
                rows.append(dict(level=level, flag_acc=acc, currency=cur, graph=g, consensus=o["correct"].mean(), lock=o["decoy_lock"].mean(), team=o["team_correct"].mean()))
            lab = f"{cur} (flag right {int(acc*100)}%)" if cur == "data_flag" else cur
            print(f"[{level}] {lab:26} " + "  ".join(f"{r['graph']}: {r['consensus']:.2f} ({r['lock']:.2f})" for r in rows if r["level"] == level and r["currency"] == cur and r["flag_acc"] == acc))
w = csv.DictWriter(open("results/e10_fair.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
