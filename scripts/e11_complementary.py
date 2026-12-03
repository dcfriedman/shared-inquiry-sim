"""E11: complementary reliability. Every agent is equally reliable overall but blurred on a different third of the sectors.
Does standing help where partners see well in different places, including under free data sharing (where v1.x predicts
standing is idle)? Tuned stage 5 parameters for the regime; fresh seeds; medium level."""
import json, csv
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for regime in ["data", "claims"]:
    tuned = json.load(open(f"results/stage5_tuning_{regime}_medium.json"))
    PROT = {"pooled": {}, "reputation": dict(do="reputation"), "earned": dict(do="earned"), "standing": tuned["standing"]["params"],
            "standing+MR": tuned["standing+MR"]["params"], "idealized updater": dict(tuned["sophisticated"]["params"], do="sophisticated")}
    for comp in [False, True]:
        for pname, kw in PROT.items():
            kw = dict(kw); do = kw.pop("do", pname.replace("+MR", ""))
            for g in ["random8", "complete"]:
                if g == "random8":
                    tc = np.concatenate([iq.run(graphs.random_regular(15, 8, seed=7100 + d), iq.IParams(eps=0.1, n=5, T=60, regime=regime, kappa=2.0, delta=0.9, do=do, complementary=comp, **kw), R=100, seed=9900 + d)["team_correct"] for d in range(5)])
                else:
                    tc = iq.run(graphs.complete(), iq.IParams(eps=0.1, n=5, T=60, regime=regime, kappa=2.0, delta=0.9, do=do, complementary=comp, **kw), R=500, seed=9950)["team_correct"]
                rows.append(dict(regime=regime, complementary=comp, protocol=pname, graph=g, team=tc.mean()))
        print(f"[{regime}, complementary={comp}] " + "  ".join(f"{r['protocol']}: {r['team']:.2f}" for r in rows if r["regime"] == regime and r["complementary"] == comp and r["graph"] == "complete"))
w = csv.DictWriter(open("results/e11_complementary.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
