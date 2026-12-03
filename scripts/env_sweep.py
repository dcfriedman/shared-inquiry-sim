"""Rosenstock-style robustness sweep: vary one environment parameter at a time from the medium baseline (gap 0.1, 5 pings,
15 agents, 60 rounds). Claims, kappa 2, tuned stage 5 parameters (not retuned per setting). Complete graph and random-k
with k = min(8, N - 1) (3 draws). Team correct (lock-in)."""
import csv, json
import numpy as np
from siq import graphs, inquiry as iq
tuned = json.load(open("results/stage5_tuning_claims_medium.json"))
PROT = ["pooled", "standing", "standing+MR", "sophisticated"]
BASE = dict(eps=0.1, n=5, N=15, T=60)
SWEEP = [("gap", "eps", [0.025, 0.05, 0.2]), ("pings", "n", [1, 2, 20]), ("agents", "N", [6, 30, 50]), ("rounds", "T", [20, 30, 120])]
rows = []
def one(setting):
    N = setting["N"]; R = 300 if N <= 15 else (150 if N <= 30 else 80)
    res = {}
    for name in PROT:
        kw = dict(eps=setting["eps"], n=setting["n"], N=N, T=setting["T"], regime="claims", kappa=2.0, delta=0.9, b=1, do=name.replace("+MR", ""))
        if name != "pooled": kw.update(tuned[name]["params"])
        k = min(8, N - 1) if (N - 1) >= 8 or N % 2 == 0 else N - 2
        rg = [iq.run(graphs.random_regular(N, k, seed=6100 + d), iq.IParams(**kw), R=R // 3, seed=6200 + d)["team_correct"] for d in range(3)]
        cp = iq.run(graphs.complete(N), iq.IParams(**kw), R=R, seed=6300)
        res[name] = (np.concatenate(rg).mean(), cp["team_correct"].mean())
    return res
settings = [("baseline", None, None)] + [(lab, key, v) for lab, key, vals in SWEEP for v in vals]
for lab, key, v in settings:
    st = dict(BASE); 
    if key: st[key] = v
    res = one(st)
    for name, (a, b) in res.items():
        rows.append(dict(setting=lab, param=key or "", value=v if key else "", protocol=name, random=a, complete=b))
    print(f"[{lab} {key or ''}={v if key else ''}] " + "  ".join(f"{nm}: {a:.2f}/{b:.2f}" for nm, (a, b) in res.items()), flush=True)
w = csv.DictWriter(open("results/env_sweep.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
