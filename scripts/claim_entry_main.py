"""Main comparison when claims convey the claimer's own estimate (claim_entry="estimate"), kappa=64 so that pooling has a
cascade problem on the complete graph. Medium level, tuned stage 5 parameters, fresh seeds."""
import json
from siq import graphs, inquiry as iq
tuned = json.load(open("results/stage5_tuning_claims_medium.json"))
for name in ["pooled", "standing", "standing+MR", "sophisticated"]:
    kw = dict(eps=0.1, n=5, T=60, regime="claims", kappa=64.0, delta=0.9, b=1, claim_entry="estimate")
    if name != "pooled":
        kw.update(tuned[name]["params"])
    kw["do"] = name.replace("+MR", "")
    r = []
    for g in ["random8", "complete"]:
        gr = graphs.GRAPHS[g](15, seed=2000) if g.startswith("random") else graphs.GRAPHS[g](15)
        o = iq.run(gr, iq.IParams(**kw), R=400, seed=4401)
        r.append(f"{g} {o['team_correct'].mean():.2f}({o['decoy_lock'].mean():.2f})")
    print(f"{name:14}", "  ".join(r), flush=True)
