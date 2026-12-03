"""The combination test: distributed evidence (split, hidden profile with a misleading survey), no final vote (member
accuracy), members acting on their beliefs during inquiry (regret per agent-round). Claims, κ = 2. Settling threshold tuned
for every protocol on calibration seeds (on member accuracy). Pure individualist = updater with a confidence threshold (no
obligation to ask); hybrid = updater with the Harman gate."""
import csv
import numpy as np
from siq import graphs, inquiry as iq
SV = ((6, 5), (2, 4), (1, 5))
base = dict(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, regime="claims", split=True, survey=SV)
PROTS = [("isolated (no communication)", "pooled", "threshold", {}, True),
         ("pooled, threshold", "pooled", "threshold", {}, False),
         ("pooled, Harman gate", "pooled", "harman", {}, False),
         ("pure individualist (updater, threshold)", "sophisticated", "threshold", dict(soph_k=0.25), False),
         ("updater + Harman gate (hybrid)", "sophisticated", "harman", dict(soph_k=0.25), False),
         ("standing + Harman gate", "standing", "harman", dict(h=2, omega=0.5), False),
         ("shared inquiry + Harman gate", "standing", "harman", dict(h=2, omega=0.5, mr=True), False)]
rows = []
for gname in ["random8", "complete"]:
    G = (lambda d: graphs.random_regular(15, 8, seed=3000 + d)) if gname == "random8" else (lambda d: graphs.complete(15))
    for label, do, rule, kw, iso in PROTS:
        mk = lambda x, A: (graphs.empty(15) if iso else A)
        grid = [0.8, 0.9, 0.95, 0.99]
        sc = [iq.run(mk(x, graphs.random_regular(15, 8, seed=900)), iq.IParams(**base, do=do, settle=rule, s_thresh=x, **kw), R=200, seed=901)["final_share_prize"].mean() for x in grid]
        sb = grid[int(np.argmax(sc))]
        outs = [iq.run(mk(sb, G(d)), iq.IParams(**base, do=do, settle=rule, s_thresh=sb, **kw), R=120, seed=7300 + d) for d in range(5)]
        mem = np.concatenate([o["final_share_prize"] for o in outs]).mean()
        team = np.concatenate([o["team_correct"] for o in outs]).mean()
        reg = np.concatenate([o["regret"] for o in outs]).mean(); act = np.concatenate([o["acting_share"] for o in outs]).mean()
        bud = np.concatenate([o["budget"] for o in outs]).mean()
        rows.append(dict(graph=gname, protocol=label, s_thresh=sb, member=mem, team=team, acting=act, regret=reg, budget=bud))
        print(f"[{gname:8}] {label:40} members {mem:.2f}  team {team:.2f}  acting on Prize {act:.2f}  regret {reg:.3f}  budget {bud:.2f}", flush=True)
w = csv.DictWriter(open("results/combination_test.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
