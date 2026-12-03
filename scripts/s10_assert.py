"""B. Assertion norms and information cascades. Shared evidence, claim sharing. A claim enters the hearer's beliefs as the
speaker's estimate, or, when asserted as a conclusion, as certainty. Norms: estimates only; free (always conclusions);
confidence-gated (conclusion once the speaker's confidence >= 0.95); commitment-gated (conclusion only once the speaker has
committed under the settling norm, i.e. after accounting for partners' possible evidence). All agents use the settling norm
for their own commitment. κ 2 and 8, two levels."""
import csv
from s10_common import *
rows = []
for level, (eps, n) in [("medium", (0.1, 5)), ("hard", (0.05, 10))]:
    for kappa in [2.0, 8.0]:
        for uname, ukw in UPTAKE.items():
            for norm, lab in [("", "estimates only"), ("free", "free (conclusions)"), ("confident", "confidence-gated"), ("committed", "commitment-gated")]:
                kw = dict(eps=eps, n=n, T=60, kappa=kappa, delta=0.9, regime="claims", claim_entry="estimate", assert_norm=norm, settle="harman", s_thresh=0.95, **ukw)
                for g in ["random8", "complete"]:
                    r = evalp(g, kw, R=400)
                    rows.append(dict(level=level, kappa=kappa, uptake=uname, norm=lab, graph=g, **r))
                rr = [x for x in rows if x["level"] == level and x["kappa"] == kappa and x["uptake"] == uname and x["norm"] == lab]
                print(f"[{level} κ={kappa}] {uname:32} {lab:20} " + "  ".join(f"{x['graph']}: team {x['team']:.2f} t {x['t_med']:.0f}" for x in rr), flush=True)
w = csv.DictWriter(open("results/s10_assert.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
