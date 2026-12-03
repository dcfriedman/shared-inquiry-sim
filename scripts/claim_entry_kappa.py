from siq import graphs, inquiry as iq
for ce in ["pings", "estimate"]:
    for k in [32.0, 64.0]:
        r = []
        for g in ["cycle", "complete"]:
            o = iq.run(graphs.GRAPHS[g](15, seed=100), iq.IParams(eps=0.1, n=5, T=60, regime="claims", kappa=k, delta=0.9, claim_entry=ce), R=300, seed=11)
            r.append(f"{g} {o['team_correct'].mean():.2f}({o['decoy_lock'].mean():.2f})")
        print(ce, k, "  ".join(r))
