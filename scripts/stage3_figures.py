import csv, glob
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
rows = []
for f in glob.glob("results/stage3_*_*.csv"):
    if "calibration" not in f: rows += list(csv.DictReader(open(f)))
deg = {"cycle": 2, "random4": 4, "teams": 4.4, "random8": 8, "complete": 14}
order = ["cycle", "random4", "teams", "random8", "complete"]
cols = {"pooled": "#888888", "reputation": "#e9c46a", "earned": "#f4a261", "random": "#2a9d8f", "standing": "#264653"}
panels = [("claims", "medium"), ("claims", "hard"), ("bounded", "medium"), ("data", "hard")]
fig, ax = plt.subplots(1, 4, figsize=(16, 3.9), sharey=True)
for a, (reg, lev) in zip(ax, panels):
    sub = [r for r in rows if r["regime"] == reg and r["level"] == lev and r["reliability"] == "equal" and r["mr"] == "False"]
    a.axhline(float(sub[0]["iso_vote"]), color="grey", ls="--", lw=1, label="isolated agents, vote")
    for do, c in cols.items():
        rr = {r["graph"]: r for r in sub if r["do"] == do}
        if rr:
            a.plot([deg[g] for g in order], [float(rr[g]["team"]) for g in order], "-o", ms=3, color=c, label=do, lw=2 if do == "standing" else 1.2)
    name = {"claims": "claim sharing", "bounded": "bounded attention (b=1)", "data": "free data sharing (control)"}[reg]
    a.set_title(f"{name}, {lev}", fontsize=10); a.set_xlabel("mean degree (cycle → complete)")
ax[0].set_ylabel("team answer correct"); ax[0].set_ylim(0.6, 1.02); ax[0].legend(fontsize=7, frameon=False, loc="lower left")
plt.tight_layout(); plt.savefig("results/stage3_hearings.png", dpi=160); print("saved")
