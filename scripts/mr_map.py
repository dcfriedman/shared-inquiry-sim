"""Parameter map for Mutual Responsiveness: coordination cost gamma x weight of a partner's verdict rho.
Shared inquiry (standing + MR), medium level, tuned h. Claims on the complete graph (where verdicts matter) and free data on
random-8 (where division matters). Team correct (median rounds to a lasting right answer)."""
import csv, json
import numpy as np
from siq import graphs, inquiry as iq
rows = []
for regime, g in [("claims", "complete"), ("data", "random8")]:
    tuned = json.load(open(f"results/stage5_tuning_{regime}_medium.json"))["standing+MR"]["params"]
    A = graphs.GRAPHS[g](15, seed=100) if g.startswith("random") else graphs.complete(15)
    ref = iq.run(A, iq.IParams(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, b=1, regime=regime, do="standing", **{k: v for k, v in tuned.items() if k != "mr"}), R=400, seed=7301)
    print(f"[{regime} {g}] standing alone: {ref['team_correct'].mean():.2f}", flush=True)
    for gamma in [0.0, 0.1, 0.25, 0.5]:
        line = []
        for rho in [0.0, 0.25, 0.5, 0.75, 1.0]:
            kw = dict(eps=0.1, n=5, T=60, kappa=2.0, delta=0.9, b=1, regime=regime, do="standing"); kw.update(tuned)
            kw.update(mr=True, gamma=gamma, rho=rho, share_verdicts=rho > 0)
            o = iq.run(A, iq.IParams(**kw), R=400, seed=7301)
            tt = o.get("time_to_answer", np.array([np.nan]))
            rows.append(dict(regime=regime, graph=g, gamma=gamma, rho=rho, team=o["team_correct"].mean(), standing_alone=ref["team_correct"].mean(), t_med=float(np.nanmedian(tt))))
            line.append(f"ρ{rho}: {o['team_correct'].mean():.2f} ({np.nanmedian(tt):.0f})")
        print(f"   γ {gamma:<4} " + "  ".join(line), flush=True)
w = csv.DictWriter(open("results/mr_map.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
