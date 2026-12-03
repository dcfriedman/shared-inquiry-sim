"""The map test: does the realistic sophisticated updater degrade when its map of the network is partial or wrong, when
the network changes, or when it is bigger, while standing (which needs no map) does not?
Usage: map_test.py KAPPA. Claims regime, medium and hard levels, random-8 graphs (5 draws), fresh seeds; tuned parameters."""
import sys, json, csv, time
import numpy as np
from siq import graphs, inquiry as iq

kappa = float(sys.argv[1])
CONDS = [("true map", {}, 15), ("half the links known", dict(map_keep=0.5), 15), ("a quarter known", dict(map_keep=0.25), 15),
         ("no map", dict(map_keep=0.0), 15), ("half the map wrong", dict(map_keep=0.5, map_false=0.5), 15),
         ("network rewires every 10 rounds", dict(rewire_every=10), 15),
         ("30 agents, true map", {}, 30), ("30 agents, half known", dict(map_keep=0.5), 30)]
rows, t0 = [], time.time()
for level, (eps, n) in [("medium", (0.1, 5)), ("hard", (0.05, 10))]:
    tuned = json.load(open(f"results/stage5_tuning_claims_{level}.json"))
    PROT = {"pooled": {}, "standing": tuned["standing"]["params"], "standing+MR": tuned["standing+MR"]["params"],
            "idealized updater": dict(tuned["sophisticated"]["params"], do="sophisticated"), "realistic updater": dict(soph_k=1.0, do="soph_net")}
    for cname, extra, N in CONDS:
        for pname, kw in PROT.items():
            kw = dict(kw); do = kw.pop("do", pname.replace("+MR", ""))
            teams, times = [], []
            for d in range(5):
                A = graphs.random_regular(N, 8, seed=4000 + d)
                o = iq.run(A, iq.IParams(N=N, eps=eps, n=n, T=60, regime="claims", kappa=kappa, delta=0.9, do=do, **kw, **extra),
                           R=120, seed=8000 + d)
                teams.append(o["team_correct"]); times.append(o["time_to_answer"])
            tc = np.concatenate(teams); tt = np.concatenate(times)
            rows.append(dict(kappa=kappa, level=level, condition=cname, protocol=pname, team=tc.mean(),
                             se=tc.std() / np.sqrt(len(tc)), median_time=float(np.median(tt[tt < 60])) if (tt < 60).any() else 60))
out = f"results/map_test_kappa{int(kappa)}.csv"
w = csv.DictWriter(open(out, "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"{out}: {time.time()-t0:.0f}s")
for level in ["medium", "hard"]:
    print(f"\n[kappa {kappa}, {level}] team answer correct (median rounds to a right answer)")
    print("   " + " " * 32 + "  ".join(f"{p[:12]:>13}" for p in ["pooled", "standing", "standing+MR", "idealized updater", "realistic updater"]))
    for cname, _, _ in CONDS:
        rr = {r["protocol"]: r for r in rows if r["level"] == level and r["condition"] == cname}
        print(f"   {cname:32}" + "  ".join(f"{rr[p]['team']:.2f} ({rr[p]['median_time']:>2.0f})".rjust(13) for p in ["pooled", "standing", "standing+MR", "idealized updater", "realistic updater"]))
