"""E10: currency, not connectivity. A fifth of sweeps are degraded (contacts inflated by 0.3); the sweeper privately sees a
flag that is right 80% of the time. Floor (pooled) agents. Currencies: claims (lead + confidence); raw results; raw results
plus the sweeper's flag (a reason bearing on how much the result shows); raw results with the true status public (oracle
upper bound). Is the density penalty a matter of what flows along edges?"""
import csv
import numpy as np
from siq import graphs, battleship as bs
rows = []
G = ["cycle", "random4", "random8", "complete"]
for level, (eps, n) in [("medium", (0.1, 5)), ("hard", (0.05, 10))]:
    for cur in ["claims", "data", "data_flag", "data_oracle"]:
        for g in G:
            if g.startswith("random"):
                outs = [bs.run(graphs.GRAPHS[g](15, seed=7200 + d), bs.Params(eps=eps, n=n, T=60, kappa=2.0, degrade_p=0.2, currency=cur), R=150, seed=9990 + d) for d in range(4)]
                tc = np.concatenate([o["team_correct"] for o in outs]); lk = np.concatenate([o["decoy_lock"] for o in outs])
                cs = np.concatenate([o["correct"] for o in outs])
            else:
                o = bs.run(graphs.GRAPHS[g](15), bs.Params(eps=eps, n=n, T=60, kappa=2.0, degrade_p=0.2, currency=cur), R=600, seed=9991)
                tc, lk, cs = o["team_correct"], o["decoy_lock"], o["correct"]
            rows.append(dict(level=level, currency=cur, graph=g, team=tc.mean(), consensus=cs.mean(), lock=lk.mean()))
        print(f"[{level}] {cur:11} " + "  ".join(f"{r['graph']}: {r['consensus']:.2f} ({r['lock']:.2f})" for r in rows if r["level"] == level and r["currency"] == cur))
w = csv.DictWriter(open("results/e10_currency.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
