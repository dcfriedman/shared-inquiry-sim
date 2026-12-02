"""Stage 3b: volume-matched controls, shared verdicts under MR, and MR dividing sectors under free data.
Usage: stage3b.py REGIME LEVEL. Reads stage 3 hearing volumes from results/stage3_REGIME_LEVEL.csv."""
import sys, csv, time
import numpy as np
from siq import graphs, inquiry as iq

regime, level = sys.argv[1], sys.argv[2]
EPS_N = {"medium": (0.10, 5), "hard": (0.05, 10)}[level]
G = ["cycle", "random4", "teams", "random8", "complete"]
R, DRAWS = 500, 5
base = dict(eps=EPS_N[0], n=EPS_N[1], T=60, regime=regime, kappa=2.0, delta=0.9, b=1)
prev = [r for r in csv.DictReader(open(f"results/stage3_{regime}_{level}.csv")) if r["reliability"] == "equal" and r["mr"] == "False"]
vol = {(r["do"], r["graph"]): float(r["s_hearing_sweeps"]) for r in prev}


def run_graph(g, p, seed, r=R):
    if g.startswith("random"):
        outs = [iq.run(graphs.GRAPHS[g](15, seed=100 + d), p, R=r // DRAWS, seed=seed + d) for d in range(DRAWS)]
        res = {k: np.concatenate([o[k] for o in outs]) for k in ["team_correct", "decoy_lock", "final_share_prize"]}
        res["stats"] = {k: np.mean([o["stats"][k] for o in outs]) for k in outs[0]["stats"]}
        return res
    return iq.run(graphs.GRAPHS[g](15), p, R=r, seed=seed)


rows, t0 = [], time.time()
for g in G:
    cells = []
    if regime != "data":
        # random hearing matched to earned hearing's volume: interpolate volume over random_frac
        target = vol[("earned", g)]
        fr = [0.05, 0.15, 0.3, 0.5]
        vs = [run_graph(g, iq.IParams(**base, do="random", random_frac=f), 77, r=150)["stats"]["hearing_sweeps"] for f in fr]
        frac = float(np.interp(target, vs, fr))
        cells.append(("random@earned", iq.IParams(**base, do="random", random_frac=frac), dict(frac=round(frac, 3), target=target)))
    # matched random exploration at standing's volume (explore sweeps happen only on every 2nd round)
    target_s = vol[("standing", g)]
    cells.append(("explore@standing", iq.IParams(**base, do="explore", explore_rate=min(1.0, 2 * target_s)), dict(target=target_s)))
    # MR with shared verdicts (and, under free data, dividing sectors)
    for do in ["pooled", "standing"]:
        cells.append((f"{do}+MR(new)", iq.IParams(**base, do=do, mr=True), {}))
    for name, p, extra in cells:
        o = run_graph(g, p, 41)
        rows.append(dict(regime=regime, level=level, graph=g, cell=name, team=o["team_correct"].mean(), lock=o["decoy_lock"].mean(),
                         share=o["final_share_prize"].mean(), volume=o["stats"]["hearing_sweeps"], moved=o["stats"]["moved"],
                         frac=extra.get("frac", ""), target_volume=extra.get("target", "")))
out = f"results/stage3b_{regime}_{level}.csv"
w = csv.DictWriter(open(out, "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{out}: {time.time()-t0:.0f}s")
for r in rows:
    print(f"  {r['graph']:9} {r['cell']:18} team {r['team']:.2f} lock {r['lock']:.2f} volume {r['volume']:.3f} (target {r['target_volume'] if r['target_volume']=='' else round(r['target_volume'],3)}) moved {r['moved']:.3f}")
