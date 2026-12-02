import csv, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load(p): return list(csv.DictReader(open(p)))
deg = {"empty": 0, "cycle": 2, "random4": 4, "teams": 4.4, "random8": 8, "complete": 14}
order = ["cycle", "random4", "teams", "random8", "complete"]

fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
# Panel A: bandit
b = load("results/stage1_bandit.csv")
for n, ls in [(10, "-"), (50, "--")]:
    for g, c in [("cycle", "#2a6f97"), ("complete", "#c0392b")]:
        pts = sorted((float(r["eps"]), float(r["correct"])) for r in b if r["graph"] == g and int(r["n"]) == n)
        ax[0].plot([p[0] for p in pts], [p[1] for p in pts], ls, color=c, marker="o", ms=3, label=f"{g}, n={n}")
ax[0].set_xscale("log"); ax[0].set_xlabel("gap ε between arms (log)"); ax[0].set_ylabel("all agents on the better arm")
ax[0].set_title("A. Two-armed bandit (1,000 rounds)", fontsize=10); ax[0].legend(fontsize=7, frameon=False)
# Panels B, C: Battleship honest decoys, by mean degree
for k, T in enumerate([60, 120]):
    s = load(f"results/stage1_battleship_T{T}.csv")
    a = ax[1 + k]
    for (eps, n), c in [((0.05, 5), "#7b2cbf"), ((0.05, 10), "#2a6f97"), ((0.1, 5), "#40916c")]:
        rr = {r["graph"]: r for r in s if r["decoys"] == "honest" and float(r["eps"]) == eps and int(r["n"]) == n}
        xs = [deg[g] for g in order]
        a.plot(xs, [float(rr[g]["correct"]) for g in order], "-o", color=c, ms=3, label=f"correct, ε={eps}, n={n}")
        a.plot(xs, [float(rr[g]["decoy_lock"]) for g in order], ":s", color=c, ms=3, label=f"Decoy lock-in, ε={eps}, n={n}")
    a.set_xlabel("mean degree (cycle → complete)"); a.set_ylim(-0.02, 1.02)
    a.set_title(f"{'B' if k == 0 else 'C'}. Battleship, honest Decoys, {T} rounds", fontsize=10)
ax[1].set_ylabel("share of runs"); ax[2].legend(fontsize=6.5, frameon=False, loc="center right")
plt.tight_layout(); plt.savefig("results/stage1_zollman.png", dpi=160)
print("saved")
