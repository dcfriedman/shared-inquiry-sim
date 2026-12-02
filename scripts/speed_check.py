"""How much slower is shared inquiry? Time until the team's answer becomes right and stays right (rounds; 60 = never),
and regret, for tuned protocols on fresh seeds."""
import json, csv
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for regime, level, (eps, n) in [("claims", "medium", (0.1, 5)), ("claims", "hard", (0.05, 10)), ("bounded", "medium", (0.1, 5)), ("data", "hard", (0.05, 10))]:
    tuned = json.load(open(f"results/stage5_tuning_{regime}_{level}.json"))
    for name in ["pooled", "standing", "standing+MR", "sophisticated"]:
        for g in ["random8", "complete"]:
            kw = dict(eps=eps, n=n, T=60, regime=regime, kappa=2.0, delta=0.9, b=1, do=name.replace("+MR", ""))
            if name != "pooled": kw.update(tuned[name]["params"])
            o = iq.run(graphs.GRAPHS[g](15, seed=2000), iq.IParams(**kw), R=500, seed=4001)
            solved = o["time_to_answer"] < 60
            rows.append(dict(regime=regime, level=level, protocol=name, graph=g, team=o["team_correct"].mean(),
                             median_time=float(np.median(o["time_to_answer"][solved])) if solved.any() else 60,
                             mean_time_solved=float(o["time_to_answer"][solved].mean()) if solved.any() else 60,
                             regret=o["regret"].mean()))
w = csv.DictWriter(open("results/speed_check.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['regime']:7} {r['level']:6} {r['graph']:8} {r['protocol']:13} team {r['team']:.2f}  rounds to settled-right answer: median {r['median_time']:.0f}, mean {r['mean_time_solved']:.1f}  regret {r['regret']:.3f}")
