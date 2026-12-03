import csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
keep = {"true map": 1.0, "half the links known": 0.5, "a quarter known": 0.25, "no map": 0.0}
cols = {"pooled": "#888888", "standing": "#264653", "standing+MR": "#2a9d8f", "idealized updater": "#e9c46a", "realistic updater": "#e76f51"}
for a, k in zip(ax, [2, 4]):
    rows = [r for r in csv.DictReader(open(f"results/map_test_kappa{k}.csv")) if r["level"] == "medium"]
    for p, c in cols.items():
        pts = sorted((keep[r["condition"]], float(r["team"])) for r in rows if r["protocol"] == p and r["condition"] in keep)
        a.plot([x for x, _ in pts], [y for _, y in pts], "-o", ms=4, color=c, lw=2.2 if p in ("standing", "realistic updater") else 1.2,
               label={"standing+MR": "shared inquiry (standing + MR)"}.get(p, p))
    a.set_title(f"Claim sharing, medium level, κ = {k} ({'calibrated' if k == 2 else 'stronger echoes'})", fontsize=10)
    a.set_xlabel("share of the network the realistic updater knows"); a.invert_xaxis()
ax[0].set_ylabel("team answer correct"); ax[0].set_ylim(0.55, 1.02); ax[1].legend(fontsize=7.5, frameon=False, loc="lower left")
plt.tight_layout(); plt.savefig("results/map_test.png", dpi=160); print("saved")
