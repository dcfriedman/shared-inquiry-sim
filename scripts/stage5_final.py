"""Stage 5: tuned protocols on fresh seeds (2000+). Usage: stage5_final.py REGIME LEVEL [stress]
stress adds: kappa=4 (stronger echoes), mixed reliability, mimic Decoys, on random8 and complete."""
import sys, json, csv, time
import numpy as np
from siq import graphs, inquiry as iq

regime, level = sys.argv[1], sys.argv[2]
stress = len(sys.argv) > 3
EPS_N = {"medium": (0.10, 5), "hard": (0.05, 10)}[level]
tuned = json.load(open(f"results/stage5_tuning_{regime}_{level}.json"))
PROT = ["pooled", "standing", "standing+MR", "thompson", "egreedy", "sophisticated", "credit", "scheduler", "review", "institution"]
R, DRAWS = 500, 5


def params(name, extra):
    kw = dict(eps=EPS_N[0], n=EPS_N[1], T=60, regime=regime, kappa=2.0, delta=0.9, b=1)
    kw.update(extra)
    if name != "pooled":
        kw.update(tuned[name]["params"])
    kw["do"] = name.replace("+MR", "")
    return iq.IParams(**kw)


def run_graph(g, p, seed):
    if g.startswith("random"):
        outs = [iq.run(graphs.GRAPHS[g](15, seed=2000 + d), p, R=R // DRAWS, seed=seed + d) for d in range(DRAWS)]
        return {k: np.concatenate([o[k] for o in outs]) for k in ["team_correct", "decoy_lock", "correct", "regret", "final_share_prize"]}
    return iq.run(graphs.GRAPHS[g](15), p, R=R, seed=seed)


conds = [("base", {}, ["cycle", "random4", "teams", "random8", "complete"])]
if stress:
    conds = [("kappa4", dict(kappa=4.0), ["random8", "complete"]), ("mixed", dict(noisy=5), ["random8", "complete"]),
             ("mimic", dict(mimic=True), ["random8", "complete"])]
rows, t0 = [], time.time()
for cname, extra, G in conds:
    iso = iq.run(graphs.empty(), iq.IParams(eps=EPS_N[0], n=EPS_N[1], T=60, regime=regime, **{k: v for k, v in extra.items() if k != "kappa"}), R=2000, seed=2999)
    for name in PROT:
        for g in G:
            o = run_graph(g, params(name, extra), 3001)
            rows.append(dict(regime=regime, level=level, cond=cname, protocol=name, graph=g, team=o["team_correct"].mean(),
                             lock=o["decoy_lock"].mean(), consensus=o["correct"].mean(), regret=o["regret"].mean(),
                             share=o["final_share_prize"].mean(), iso_vote=iso["team_correct"].mean()))
tag = "stress" if stress else "base"
out = f"results/stage5_{tag}_{regime}_{level}.csv"
w = csv.DictWriter(open(out, "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{out}: {time.time()-t0:.0f}s")
for cname, _, G in conds:
    print(f" [{cname}] team (lock-in) regret ; isolated vote {rows[[r['cond'] for r in rows].index(cname)]['iso_vote']:.2f}")
    for name in PROT:
        rr = {r["graph"]: r for r in rows if r["cond"] == cname and r["protocol"] == name}
        print(f"   {name:13} " + "  ".join(f"{g[:7]}:{rr[g]['team']:.2f}({rr[g]['lock']:.2f}) r{rr[g]['regret']:.3f}" for g in G))
