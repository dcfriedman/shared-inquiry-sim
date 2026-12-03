"""Assertion norms under distributed evidence (hidden profile, misleading survey). Claims enter as the speaker's estimate,
or as certainty when asserted as a conclusion. Norms: estimates only; free; confidence-gated (confidence >= the commitment
threshold); commitment-gated (only once committed under the settling norm). All agents commit under the settling norm;
threshold tuned per cell on member accuracy. κ 2 and 8."""
import csv
from s10_common import *
rows = []
for kappa in [2.0, 8.0]:
    for uname, ukw in UPTAKE.items():
        for norm, lab in [("", "estimates only"), ("free", "free (conclusions)"), ("confident", "confidence-gated"), ("committed", "commitment-gated")]:
            kw = dict(eps=0.1, n=5, T=60, kappa=kappa, delta=0.9, regime="claims", split=True, survey=SV, claim_entry="estimate",
                      assert_norm=norm, settle="harman", **ukw)
            b = tune(kw, [dict(s_thresh=s) for s in [0.8, 0.9, 0.95, 0.99]])
            for g in ["random8", "complete"]:
                r = evalp(g, dict(kw, **b), R=500)
                rows.append(dict(kappa=kappa, uptake=uname, norm=lab, graph=g, params=str(b), **r))
            rr = [x for x in rows if x["kappa"] == kappa and x["uptake"] == uname and x["norm"] == lab]
            print(f"[κ={kappa}] {uname:32} {lab:20} " + "  ".join(f"{x['graph']}: members {x['member']:.2f} team {x['team']:.2f}" for x in rr) + f"  {b}", flush=True)
w = csv.DictWriter(open("results/s11_assert_split.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
