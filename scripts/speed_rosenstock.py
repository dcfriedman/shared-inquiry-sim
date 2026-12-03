"""Does internalizing Zollman cost speed where Zollman fails? Every protocol retuned per setting (accuracy first, ties broken
by speed), then fresh seeds. Median rounds to a lasting right answer (over runs that get one) and team correct.
Settings: claim weights κ 2, 8, 32 at the baseline; and Rosenstock's conditions where dense communication should win:
easy (gap 0.2), evidence-rich (20 pings), large (50 agents). Complete graph, claims."""
import csv, itertools
import numpy as np
from siq import graphs, inquiry as iq
GRID = {"pooled": [{}],
        "standing": [dict(h=h, omega=w) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
        "standing+MR": [dict(h=h, omega=w, mr=True) for h, w in itertools.product([1, 2, 3], [0.0, 0.5, 1.0])],
        "updater": [dict(soph_k=x) for x in [0.01, 0.03, 0.06, 0.1, 0.25, 0.5, 1.0]]}
SET = [("κ 2", dict(kappa=2.0), 15), ("κ 8", dict(kappa=8.0), 15), ("κ 32", dict(kappa=32.0), 15),
       ("easy: gap 0.2", dict(kappa=2.0, eps=0.2), 15), ("rich: 20 pings", dict(kappa=2.0, n=20), 15),
       ("large: 50 agents", dict(kappa=2.0), 50)]
def tmed(o):
    t = o["time_to_answer"]; t = t[t < 60]
    return float(np.median(t)) if len(t) else 60.0
rows = []
for lab, extra, N in SET:
    base = dict(N=N, eps=0.1, n=5, T=60, delta=0.9, b=1, regime="claims"); base.update(extra)
    R1, R2 = (150, 400) if N == 15 else (40, 100)
    line = []
    for name, grid in GRID.items():
        do = "sophisticated" if name == "updater" else name.replace("+MR", "")
        sc = []
        for kw in grid:
            o = iq.run(graphs.complete(N), iq.IParams(**base, do=do, **kw), R=R1, seed=901)
            sc.append(o["team_correct"].mean() - 0.001 * tmed(o))
        best = grid[int(np.argmax(sc))]
        o = iq.run(graphs.complete(N), iq.IParams(**base, do=do, **best), R=R2, seed=7601)
        rows.append(dict(setting=lab, protocol=name, team=o["team_correct"].mean(), t_median=tmed(o), params=str(best)))
        line.append(f"{name}: {o['team_correct'].mean():.2f} in {tmed(o):.0f}")
    print(f"[{lab}] " + " | ".join(line), flush=True)
w = csv.DictWriter(open("results/speed_rosenstock.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
