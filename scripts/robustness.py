"""Robustness: rerun the main comparison under each modelling choice set aside on 2 Dec 2026. Tuned stage 5 parameters;
fresh seeds; claim sharing; complete graph and random-8 (5 draws)."""
import json, csv
import numpy as np
from siq import graphs, inquiry as iq
VARIANTS = [("decided model", {}), ("no decay (claims accumulate forever)", dict(claim_mode="accumulate")),
            ("current claims only", dict(claim_mode="current")), ("heard claims keep counting", dict(heard_replaces=False)),
            ("no verified bonus (omega 0)", dict(omega=0.0)), ("full verified bonus (omega 1)", dict(omega=1.0)),
            ("hearings take priority every round", dict(hear_every=1)), ("defeat judged on full beliefs", dict(defeat_on="all"))]
rows = []
for level, (eps, n) in [("medium", (0.1, 5)), ("hard", (0.05, 10))]:
    tuned = json.load(open(f"results/stage5_tuning_claims_{level}.json"))
    PROT = {"pooled": {}, "standing": tuned["standing"]["params"], "standing+MR": tuned["standing+MR"]["params"],
            "idealized updater": dict(tuned["sophisticated"]["params"], do="sophisticated")}
    for vname, vkw in VARIANTS:
        line = []
        for pname, kw in PROT.items():
            kw = dict(kw); do = kw.pop("do", pname.replace("+MR", ""))
            kw.update({k: v for k, v in vkw.items() if not (k == "omega" and pname in ("pooled", "idealized updater"))})
            tcs = []
            for g in ["random8", "complete"]:
                if g == "random8":
                    tc = np.concatenate([iq.run(graphs.random_regular(15, 8, seed=7000 + d), iq.IParams(eps=eps, n=n, T=60, regime="claims", kappa=2.0, delta=0.9, do=do, **kw), R=100, seed=9500 + d)["team_correct"] for d in range(5)])
                else:
                    tc = iq.run(graphs.complete(), iq.IParams(eps=eps, n=n, T=60, regime="claims", kappa=2.0, delta=0.9, do=do, **kw), R=500, seed=9600)["team_correct"]
                rows.append(dict(level=level, variant=vname, protocol=pname, graph=g, team=tc.mean()))
                tcs.append(tc.mean())
            line.append(f"{pname}: {tcs[1]:.2f}")
        print(f"[{level}] {vname:38} complete: " + "  ".join(line))
w = csv.DictWriter(open("results/robustness.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
