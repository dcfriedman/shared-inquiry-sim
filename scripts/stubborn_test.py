"""Stubborn-teammate test: 1-3 agents always claim the same Decoy at high confidence. The blunt rule counts a claimed sector
once at the HIGHEST confidence among claimants, so one confident wrong voice weighs as much as a chorus. Standing checks
claims and defeats them on its own evidence. Reputation weighting (the reliabilist's best case) is included.
Tuned parameters from stage 5; fresh seeds; team answer over honest agents only."""
import json, csv
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for level, (eps, n) in [("medium", (0.1, 5)), ("hard", (0.05, 10))]:
    tuned = json.load(open(f"results/stage5_tuning_claims_{level}.json"))
    PROT = {"pooled": {}, "reputation": dict(do="reputation"), "standing": tuned["standing"]["params"],
            "standing+MR": tuned["standing+MR"]["params"], "idealized updater": dict(tuned["sophisticated"]["params"], do="sophisticated"),
            "realistic updater": dict(soph_k=1.0, do="soph_net")}
    for k in [0, 1, 2, 3]:
        for pname, kw in PROT.items():
            kw = dict(kw); do = kw.pop("do", pname.replace("+MR", ""))
            res = {}
            for g in ["random8", "complete"]:
                if g == "random8":
                    outs = [iq.run(graphs.random_regular(15, 8, seed=6000 + d), iq.IParams(eps=eps, n=n, T=60, regime="claims", kappa=2.0, delta=0.9, do=do, stubborn=k, **kw), R=120, seed=9300 + d) for d in range(5)]
                    tc = np.concatenate([o["team_honest"] for o in outs])
                else:
                    tc = iq.run(graphs.complete(), iq.IParams(eps=eps, n=n, T=60, regime="claims", kappa=2.0, delta=0.9, do=do, stubborn=k, **kw), R=600, seed=9400)["team_honest"]
                res[g] = tc.mean()
                rows.append(dict(level=level, stubborn=k, protocol=pname, graph=g, team=tc.mean()))
        print(f"[{level}, {k} stubborn] " + "  ".join(f"{r['protocol']}: {r['team']:.2f}" for r in rows if r["level"] == level and r["stubborn"] == k and r["graph"] == "complete"))
w = csv.DictWriter(open("results/stubborn_test.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
