"""A. Consultation scope before commitment. Distributed evidence (hidden profile, misleading common survey), claims, κ 2.
Whom must an agent consult about evidence it lacks before committing? inclusive (every partner positioned to hold it);
track-record-gated (only partners whose record is at least the median; others' evidence presumed low-impact); value-of-
information targeted (only where its own estimate gives the unexamined option at least probability p of beating its answer),
with p tuned either for accuracy or for accuracy per unit budget. Commitment threshold tuned per cell on member accuracy.
Populations: all partners equally reliable; five of fifteen with noisier instruments."""
import csv
from s10_common import *
rows = []
for pop, extra in [("equally reliable", {}), ("mixed reliability", dict(noisy=5))]:
    for uname, ukw in UPTAKE.items():
        base = dict(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, regime="claims", split=True, survey=SV, settle="harman", **ukw, **extra)
        cells = [("inclusive", dict(consult_scope="all"), "member"), ("track-record-gated", dict(consult_scope="record"), "member"),
                 ("VOI-targeted (tuned for accuracy)", dict(consult_scope="voi"), "member"),
                 ("VOI-targeted (tuned for efficiency)", dict(consult_scope="voi"), "eff")]
        for cname, ckw, key in cells:
            grid = [dict(s_thresh=s) for s in [0.8, 0.9, 0.95, 0.99]]
            if ckw["consult_scope"] == "voi":
                grid = [dict(s_thresh=s, voi_p=v) for s in [0.9, 0.95, 0.99] for v in [0.02, 0.05, 0.1, 0.2, 0.3]]
            b = tune(dict(base, **ckw), grid, key)
            for g in ["random8", "complete"]:
                r = evalp(g, dict(base, **ckw, **b))
                rows.append(dict(population=pop, uptake=uname, scope=cname, graph=g, params=str(b), per_budget=r["member"] / r["budget"], **r))
            rr = [x for x in rows if x["population"] == pop and x["uptake"] == uname and x["scope"] == cname]
            print(f"[{pop}] {uname:32} {cname:36} " + "  ".join(f"{x['graph']}: members {x['member']:.2f} team {x['team']:.2f} budget {x['budget']:.2f}" for x in rr) + f"  {b}", flush=True)
w = csv.DictWriter(open("results/s10_consult.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
