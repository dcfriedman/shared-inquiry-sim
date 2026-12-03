"""D. Testimony as agenda-setting. A partner's live claim keeps the question open (blocks commitment) until the hearer has
tested it or it has been answered (defeated), with no change to how claims enter belief. Closure rules: confidence threshold;
settling norm (claims at medium or high confidence block); settling norm with every live claim blocking (agenda-setting).
Shared evidence (cascade setting, κ 2 and 8) and distributed evidence (κ 2)."""
import csv
from s10_common import *
rows = []
CL = [("threshold", dict(settle="threshold")), ("settling norm", dict(settle="harman")), ("settling norm + agenda-setting", dict(settle="harman", live_block_all=True))]
for setting, skw in [("shared evidence κ 2", dict(kappa=2.0)), ("shared evidence κ 8", dict(kappa=8.0)), ("distributed evidence κ 2", dict(kappa=2.0, split=True, survey=SV))]:
    for uname, ukw in UPTAKE.items():
        for cname, ckw in CL:
            kw = dict(eps=0.1, n=5, T=60, delta=0.9, regime="claims", s_thresh=0.95, **skw, **ukw, **ckw)
            for g in ["random8", "complete"]:
                r = evalp(g, kw, R=400)
                rows.append(dict(setting=setting, uptake=uname, closure=cname, graph=g, **r))
            rr = [x for x in rows if x["setting"] == setting and x["uptake"] == uname and x["closure"] == cname]
            print(f"[{setting}] {uname:32} {cname:32} " + "  ".join(f"{x['graph']}: team {x['team']:.2f} members {x['member']:.2f}" for x in rr), flush=True)
w = csv.DictWriter(open("results/s10_agenda.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
