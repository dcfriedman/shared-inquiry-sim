"""Split evidence, Harman gate and hard gate: settling threshold tuned for every protocol on calibration seeds, then fresh
seeds over 5 random-8 draws and the complete graph (15 agents), and a 6-agent complete team."""
import csv
import numpy as np
from siq import graphs, inquiry as iq
SV = ((6, 5), (2, 4), (1, 5))
base = dict(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, regime="claims", split=True, survey=SV)
PROTS = {"pooled": {}, "standing": dict(h=2, omega=0.5), "standing+MR": dict(h=2, omega=0.5, mr=True),
         "sophisticated": dict(soph_k=0.25), "soph_net": dict(soph_k=1.0)}
rows = []
for rule in ["harman", "hard"]:
    for name, kw in PROTS.items():
        do = name.replace("+MR", "")
        grid = [0.8, 0.9, 0.95, 0.99] if rule == "harman" else [0.9]
        sc = [iq.run(graphs.random_regular(15, 8, seed=900), iq.IParams(**base, do=do, settle=rule, s_thresh=x, **kw), R=250, seed=901)["team_correct"].mean() for x in grid]
        s_best = grid[int(np.argmax(sc))]
        res = {}
        outs = [iq.run(graphs.random_regular(15, 8, seed=3000 + d), iq.IParams(**base, do=do, settle=rule, s_thresh=s_best, **kw), R=200, seed=7000 + d) for d in range(5)]
        res["random8"] = (np.mean([o["team_correct"].mean() for o in outs]), np.mean([o["budget"].mean() for o in outs]))
        o = iq.run(graphs.complete(15), iq.IParams(**base, do=do, settle=rule, s_thresh=s_best, **kw), R=800, seed=7100)
        res["complete15"] = (o["team_correct"].mean(), o["budget"].mean())
        o = iq.run(graphs.complete(6), iq.IParams(N=6, **base, do=do, settle=rule, s_thresh=s_best, **kw), R=1500, seed=7200)
        res["complete6"] = (o["team_correct"].mean(), o["budget"].mean())
        for g, (tc, bu) in res.items():
            rows.append(dict(rule=rule, protocol=name, s_thresh=s_best, graph=g, team=tc, budget=bu))
        print(f"{rule:6} {name:13} s={s_best:<4} " + "  ".join(f"{g}: {tc:.2f} (budget {bu:.2f})" for g, (tc, bu) in res.items()))
w = csv.DictWriter(open("results/split_parity.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
