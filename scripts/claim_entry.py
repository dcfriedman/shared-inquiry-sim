"""Robustness: claims as pseudo-pings at the Prize rate (contacts and misses) instead of pseudo-contacts only. kappa is
recalibrated under pooling (same target as before: a real cascade problem on dense graphs, none on the cycle), then the main
comparison is rerun with tuned stage 5 parameters."""
import json
import numpy as np
from siq import graphs, inquiry as iq
print("calibration under pooling, medium level: team (lock-in) on cycle / random8 / complete")
for k in [2.0, 4.0, 8.0, 16.0]:
    r = []
    for g in ["cycle", "random8", "complete"]:
        o = iq.run(graphs.GRAPHS[g](15, seed=100), iq.IParams(eps=0.1, n=5, T=60, regime="claims", kappa=k, delta=0.9, claim_entry="pings"), R=400, seed=11)
        r.append(f"{o['team_correct'].mean():.2f}({o['decoy_lock'].mean():.2f})")
    print(f"  kappa {k:<4}: " + "  ".join(r))
