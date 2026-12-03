import numpy as np
from siq import graphs, inquiry as iq
SV = ((6, 5), (2, 4), (1, 5))
UPTAKE = {"pooled uptake": dict(do="pooled"),
          "count-once uptake": dict(do="sophisticated", soph_k=0.25),
          "hearings (standing)": dict(do="standing", h=2, omega=0.5),
          "hearings + MR (shared inquiry)": dict(do="standing", h=2, omega=0.5, mr=True)}
def G(g, d=0):
    return graphs.complete(15) if g == "complete" else graphs.random_regular(15, 8, seed=3000 + d)
def evalp(g, kw, R=600):
    if g == "complete":
        outs = [iq.run(G(g), iq.IParams(**kw), R=R, seed=7900)]
    else:
        outs = [iq.run(G(g, d), iq.IParams(**kw), R=R // 5, seed=7900 + d) for d in range(5)]
    cat = lambda k: np.concatenate([o[k] for o in outs])
    t = cat("time_to_answer")
    return dict(member=cat("final_share_prize").mean(), team=cat("team_correct").mean(), budget=cat("budget").mean(),
                acting=cat("acting_share").mean(), t_med=float(np.median(t[t < 60])) if (t < 60).any() else 60.0)
def tune(kw, grid, key="member", R=150):
    best, bs = None, -1e9
    for g in grid:
        o = iq.run(graphs.random_regular(15, 8, seed=900), iq.IParams(**kw, **g), R=R, seed=901)
        v = o["final_share_prize"].mean() if key == "member" else o["final_share_prize"].mean() / max(o["budget"].mean(), 1e-9)
        if v > bs: best, bs = g, v
    return best
