import csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows = list(csv.DictReader(open("results/stage2_T60_hard_medium_easy.csv")))
deg = {"cycle": 2, "random4": 4, "teams": 4.4, "random8": 8, "complete": 14}
order = ["cycle", "random4", "teams", "random8", "complete"]
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
for a, d in zip(ax, ["hard", "medium", "easy"]):
    sub = [r for r in rows if r["difficulty"] == d]
    iso = [r for r in sub if r["regime"] == "isolated"][0]
    a.axhline(float(iso["Vn"]), color="grey", ls="--", lw=1, label="isolated agents, majority vote")
    a.axhline(float(iso["V1"]), color="grey", ls=":", lw=1, label="isolated agent alone")
    series = [("data", "", "#40916c", "free data sharing")] + \
             [("claims", k, c, f"claims, κ={k}") for k, c in [("1.0", "#f4a261"), ("2.0", "#e76f51"), ("4.0", "#9d0208")]] + \
             [("bounded", "4.0", "#2a6f97", "bounded attention (b=2), κ=4")]
    for reg, k, c, lab in series:
        rr = {r["graph"]: r for r in sub if r["regime"] == reg and r["kappa"] == k}
        a.plot([deg[g] for g in order], [float(rr[g]["team"]) for g in order], "-o", ms=3, color=c, label=lab)
    eps_n = {"hard": "ε=0.05, n=10", "medium": "ε=0.1, n=5", "easy": "ε=0.2, n=5"}[d]
    a.set_title(f"{d.capitalize()} ({eps_n}), 60 rounds", fontsize=10)
    a.set_xlabel("mean degree (cycle → complete)"); a.set_ylim(0.4, 1.02)
ax[0].set_ylabel("team answer correct (plurality of leads)")
ax[2].legend(fontsize=6.8, frameon=False, loc="lower left")
plt.tight_layout(); plt.savefig("results/stage2_cascades.png", dpi=160); print("saved")
