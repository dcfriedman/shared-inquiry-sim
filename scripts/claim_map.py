"""Where does the cascade regime begin? Claim weight kappa x how claims enter belief (contacts; the claimer's estimate),
complete graph, claims, medium level, tuned stage 5 parameters. Team correct (lock-in)."""
import csv, json
from siq import graphs, inquiry as iq
tuned = json.load(open("results/stage5_tuning_claims_medium.json"))
rows = []
for ce in ["contacts", "estimate"]:
    for k in [0.5, 1, 2, 4, 8, 16, 32, 64]:
        line = []
        for name in ["pooled", "standing", "standing+MR", "sophisticated"]:
            kw = dict(eps=0.1, n=5, T=60, kappa=float(k), delta=0.9, b=1, regime="claims", claim_entry=ce)
            if name != "pooled":
                kw.update(tuned[name]["params"])
            kw["do"] = name.replace("+MR", "")
            o = iq.run(graphs.complete(15), iq.IParams(**kw), R=300, seed=7401)
            rows.append(dict(entry=ce, kappa=k, protocol=name, team=o["team_correct"].mean(), lock=o["decoy_lock"].mean()))
            line.append(f"{name}: {o['team_correct'].mean():.2f}")
        print(f"[{ce:8} κ={k:<4}] " + "  ".join(line), flush=True)
w = csv.DictWriter(open("results/claim_map.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
