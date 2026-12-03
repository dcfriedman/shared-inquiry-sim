"""Corroboration test: where each agent's own evidence is thin, agreement among partners is real information. The blunt
"count agreement once" rule (idealized updater) throws it away; does it fall behind standing / shared inquiry?
Every protocol is re-tuned for each condition on calibration seeds (same grid-search procedure), then run on fresh seeds.
Claim sharing, medium gap (eps = 0.1), kappa = 2, decay 0.9. Usage: corroboration_test.py PART (1 or 2)."""
import sys, csv, time, itertools
import numpy as np
from siq import graphs, inquiry as iq

part = int(sys.argv[1])
CONDS = [("10 rounds, 1 ping", 10, 1, 15), ("10 rounds, 5 pings", 10, 5, 15), ("20 rounds, 1 ping", 20, 1, 15),
         ("20 rounds, 2 pings", 20, 2, 15), ("60 rounds, 1 ping", 60, 1, 15), ("20 rounds, 1 ping, 30 agents", 20, 1, 30)]
CONDS = CONDS[:3] if part == 1 else CONDS[3:]
GRIDS = {"pooled": [{}],
         "standing": [dict(h=h, omega=w) for h, w in itertools.product([1, 2], [0.0, 0.5, 1.0])],
         "standing+MR": [dict(h=h, omega=w, mr=True) for h, w in itertools.product([1, 2], [0.0, 0.5, 1.0])],
         "idealized updater": [dict(do="sophisticated", soph_k=x) for x in [0.25, 0.5, 1, 2, 4]],
         "realistic updater": [dict(do="soph_net", soph_k=x) for x in [0.25, 0.5, 1, 2, 4]]}
rows, t0 = [], time.time()
for cname, T, n, N in CONDS:
    base = dict(N=N, eps=0.1, n=n, T=T, regime="claims", kappa=2.0, delta=0.9)
    iso = iq.run(graphs.empty(N), iq.IParams(**base), R=1500, seed=9000)
    for pname, grid in GRIDS.items():
        def mk(kw):
            kw = dict(kw); do = kw.pop("do", pname.replace("+MR", ""))
            return iq.IParams(**base, do=do, **kw)
        sc = [np.mean([iq.run(graphs.GRAPHS[g](N, seed=910) if g != "complete" else graphs.complete(N), mk(kw), R=200, seed=911)["team_correct"].mean()
                       for g in ["random8", "complete"]]) for kw in grid]
        best = grid[int(np.argmax(sc))]
        res = {}
        for g in ["random8", "complete"]:
            if g == "random8":
                outs = [iq.run(graphs.random_regular(N, 8, seed=5000 + d), mk(best), R=120, seed=9100 + d) for d in range(5)]
                tc = np.concatenate([o["team_correct"] for o in outs]); sh = np.concatenate([o["final_share_prize"] for o in outs])
            else:
                o = iq.run(graphs.complete(N), mk(best), R=600, seed=9200); tc, sh = o["team_correct"], o["final_share_prize"]
            res[g] = (tc.mean(), sh.mean())
            rows.append(dict(condition=cname, T=T, n=n, N=N, protocol=pname, graph=g, team=tc.mean(), share=sh.mean(),
                             params=str(best), iso_vote=iso["team_correct"].mean(), iso_one=iso["final_share_prize"].mean()))
    print(f"\n== {cname}: isolated one {iso['final_share_prize'].mean():.2f}, vote {iso['team_correct'].mean():.2f}   ({time.time()-t0:.0f}s)")
    for pname in GRIDS:
        rr = {r["graph"]: r for r in rows if r["condition"] == cname and r["protocol"] == pname}
        print(f"   {pname:18} random8 {rr['random8']['team']:.2f} (agents right {rr['random8']['share']:.2f})   complete {rr['complete']['team']:.2f} (agents right {rr['complete']['share']:.2f})   tuned {rr['complete']['params']}")
w = csv.DictWriter(open(f"results/corroboration_part{part}.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
