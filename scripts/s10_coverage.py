"""C. Coverage knowledge: how does an agent know which partners hold evidence it lacks? given (it knows who observes what);
announced (it learns from partners' announced plans, which requires Mutual Responsiveness); silence (it assumes a partner
with important evidence would be asserting it; Goldberg's coverage reliability). Distributed evidence, claims, κ 2,
inclusive consultation, threshold tuned per cell on member accuracy."""
import csv
from s10_common import *
rows = []
for uname, ukw in UPTAKE.items():
    for cov in ["given", "announced", "silence"]:
        kw = dict(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, regime="claims", split=True, survey=SV, settle="harman", coverage=cov, **ukw)
        b = tune(kw, [dict(s_thresh=s) for s in [0.8, 0.9, 0.95, 0.99]])
        for g in ["random8", "complete"]:
            r = evalp(g, dict(kw, **b))
            rows.append(dict(uptake=uname, coverage=cov, graph=g, params=str(b), **r))
        rr = [x for x in rows if x["uptake"] == uname and x["coverage"] == cov]
        print(f"{uname:32} {cov:10} " + "  ".join(f"{x['graph']}: members {x['member']:.2f} team {x['team']:.2f} budget {x['budget']:.2f}" for x in rr), flush=True)
w = csv.DictWriter(open("results/s10_coverage.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
