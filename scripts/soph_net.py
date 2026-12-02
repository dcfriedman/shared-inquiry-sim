"""H3 follow-up: a realistic sophisticated updater that must infer which claims are echoes from the network.
Tuned (weight multiplier) on calibration seeds, then run on fresh seeds against tuned standing, shared inquiry and the
idealized updater."""
import json, csv
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for regime, level, (eps, n) in [("claims", "medium", (0.1, 5)), ("claims", "hard", (0.05, 10)), ("bounded", "medium", (0.1, 5))]:
    base = dict(eps=eps, n=n, T=60, regime=regime, kappa=2.0, delta=0.9, b=1)
    tuned = json.load(open(f"results/stage5_tuning_{regime}_{level}.json"))
    grid = [0.25, 0.5, 1.0, 2.0]
    sc = [np.mean([iq.run(graphs.GRAPHS[g](15, seed=900), iq.IParams(**base, do="soph_net", soph_k=x), R=300, seed=901)["team_correct"].mean()
                   for g in ["random4", "random8", "complete"]]) for x in grid]
    best = grid[int(np.argmax(sc))]
    for stress, extra in [("base", {}), ("kappa4", dict(kappa=4.0))]:
        for name, kw in [("pooled", {}), ("standing", tuned["standing"]["params"]), ("standing+MR", tuned["standing+MR"]["params"]),
                         ("sophisticated", tuned["sophisticated"]["params"]), ("soph_net", dict(soph_k=best))]:
            for g in ["random8", "complete"]:
                k2 = dict(base); k2.update(extra); k2.update(kw); k2["do"] = name.replace("+MR", "")
                o = iq.run(graphs.GRAPHS[g](15, seed=2000), iq.IParams(**k2), R=500, seed=5001)
                solved = o["time_to_answer"] < 60
                rows.append(dict(regime=regime, level=level, stress=stress, protocol=name, graph=g, team=o["team_correct"].mean(),
                                 lock=o["decoy_lock"].mean(), median_time=float(np.median(o["time_to_answer"][solved])) if solved.any() else 60,
                                 soph_net_k=best))
w = csv.DictWriter(open("results/soph_net.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows:
    if r["graph"] == "complete":
        print(f"{r['regime']:7} {r['level']:6} {r['stress']:6} {r['protocol']:13} team {r['team']:.2f} lock {r['lock']:.2f} median rounds {r['median_time']:.0f}")
