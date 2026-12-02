"""Stage 2: cascades under claim sharing and bounded attention, with the isolated-ensemble ladder.

For each difficulty level, the empty graph (agents who never communicate) gives three references at the
same budget (every protocol here spends one sweep per agent per round, so n_B = 15 for all):
  V1 = share of isolated agents whose final lead is the Prize (one agent alone)
  Vn = the plurality of the 15 isolated agents' final leads is the Prize (majority vote)
  Tn = at least one isolated agent's final lead is the Prize (pass@n)
Each networked protocol is graded by its team answer (plurality of final leads) against these.
Random graphs are averaged over 5 draws.
"""
import sys, time, itertools, csv
import numpy as np
from siq import graphs, battleship as bs

T = int(sys.argv[1]) if len(sys.argv) > 1 else 60
DIFF = {"hard": (0.05, 10), "medium": (0.10, 5), "easy": (0.20, 5)}
if len(sys.argv) > 2:
    DIFF = {k: DIFF[k] for k in sys.argv[2].split(",")}
G = ["cycle", "random4", "teams", "random8", "complete"]
KAPPA = [0.5, 1.0, 2.0, 4.0]
R = 1000
DRAWS = 5


def run_graph(g, p, seed):
    if g.startswith("random"):
        outs = [bs.run(graphs.GRAPHS[g](15, seed=100 + d), p, R=R // DRAWS, seed=seed + d) for d in range(DRAWS)]
        return {k: np.concatenate([o[k] for o in outs]) for k in outs[0] if outs[0][k].ndim == 1}
    return bs.run(graphs.GRAPHS[g](15), p, R=R, seed=seed)


rows, t0 = [], time.time()
for dname, (eps, n) in DIFF.items():
    iso = bs.run(graphs.empty(), bs.Params(eps=eps, n=n, T=T), R=R, seed=5)
    ref = dict(V1=iso["final_share_prize"].mean(), Vn=iso["team_correct"].mean(), Tn=iso["any_correct"].mean())
    rows.append(dict(difficulty=dname, regime="isolated", kappa="", graph="empty", T=T, **{k: round(v, 4) for k, v in ref.items()},
                     team=ref["Vn"], correct=iso["correct"].mean(), decoy_lock=iso["decoy_lock"].mean(),
                     regret=iso["regret"].mean(), diversity=iso["diversity"].mean(), lost=iso["lost_discovery"].mean()))
    for regime in ["data", "claims", "bounded"]:
        for kappa in ([None] if regime == "data" else KAPPA):
            for g in G:
                p = bs.Params(eps=eps, n=n, T=T, regime=regime, kappa=kappa or 1.0)
                o = run_graph(g, p, seed=31)
                rows.append(dict(difficulty=dname, regime=regime, kappa=kappa or "", graph=g, T=T,
                                 **{k: round(v, 4) for k, v in ref.items()},
                                 team=o["team_correct"].mean(), correct=o["correct"].mean(),
                                 decoy_lock=o["decoy_lock"].mean(), regret=o["regret"].mean(),
                                 diversity=o["diversity"].mean(), lost=o["lost_discovery"].mean()))
tag = "_".join(DIFF)
with open(f"results/stage2_T{T}_{tag}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{time.time()-t0:.0f}s, T={T}")
for dname in DIFF:
    r0 = [r for r in rows if r["difficulty"] == dname and r["regime"] == "isolated"][0]
    print(f"\n[{dname}] isolated references: one agent {r0['V1']:.2f}, vote {r0['Vn']:.2f}, pass@15 {r0['Tn']:.2f}")
    print("  regime  kappa | team answer correct (decoy lock-in) by graph: " + "  ".join(G))
    for regime in ["data", "claims", "bounded"]:
        for kappa in ([""] if regime == "data" else KAPPA):
            rr = {r["graph"]: r for r in rows if r["difficulty"] == dname and r["regime"] == regime and r["kappa"] == kappa}
            print(f"  {regime:7} {str(kappa):5} | " + "  ".join(f"{rr[g]['team']:.2f}({rr[g]['decoy_lock']:.2f})" for g in G))
