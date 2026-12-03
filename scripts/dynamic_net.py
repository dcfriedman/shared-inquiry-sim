"""Dynamic networks: the actual network is redrawn every k rounds (random-8). The realistic updater's map is the initial
network (never updated), or catches up after a lag. Standing needs no map; the idealized updater is given the truth.
Claims, medium, kappa 2 and 4, tuned parameters, 5 network draws. Team correct."""
import csv, json
import numpy as np
from siq import graphs, inquiry as iq
tuned = json.load(open("results/stage5_tuning_claims_medium.json"))
PROT = {"pooled": {}, "standing": tuned["standing"]["params"], "standing+MR": tuned["standing+MR"]["params"],
        "idealized updater": dict(tuned["sophisticated"]["params"], do="sophisticated"),
        "realistic, map never updated": dict(soph_k=1.0, do="soph_net", map_lag=-1),
        "realistic, map lag 5": dict(soph_k=1.0, do="soph_net", map_lag=5),
        "realistic, map current": dict(soph_k=1.0, do="soph_net", map_lag=0)}
rows = []
for kappa in [2.0, 4.0]:
    for every in [0, 20, 10, 5, 2]:
        line = []
        for pname, kw in PROT.items():
            kw = dict(kw); do = kw.pop("do", pname.replace("+MR", ""))
            o = [iq.run(graphs.random_regular(15, 8, seed=4000 + d), iq.IParams(eps=0.1, n=5, T=60, regime="claims", kappa=kappa, delta=0.9, b=1,
                        do=do, rewire_every=every, **kw), R=80, seed=8100 + d) for d in range(5)]
            v = np.concatenate([x["team_correct"] for x in o]).mean()
            rows.append(dict(kappa=kappa, rewire_every=every, protocol=pname, team=v)); line.append(f"{pname}: {v:.2f}")
        print(f"[κ={kappa} rewire every {every or 'never'}] " + " | ".join(line), flush=True)
w = csv.DictWriter(open("results/dynamic_net.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
