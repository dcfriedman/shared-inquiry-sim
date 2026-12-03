"""Power for the Phase 1 confirmatory tests, by simulation.
Episodes are paired by item (every condition runs every item). Item difficulty varies (logit sd 1.5), so outcomes are
correlated within an item. Superiority: McNemar test, two-sided, alpha 0.05/5 = 0.01 (Bonferroni over D1, D2, D3, D8, D13;
Holm is less conservative). Non-inferiority: one-sided paired test of difference > -margin, alpha 0.01.
Effect sizes come from Phase 0 (complete graph, claims, medium) and are shrunk, since LLM teams will not show simulation-sized
effects. Baseline accuracy of the comparison condition: 0.60."""
import csv
import numpy as np
from scipy.stats import norm
rng = np.random.default_rng(1)
logit = lambda p: np.log(p / (1 - p)); expit = lambda x: 1 / (1 + np.exp(-x))
SD, BASE, ALPHA = 1.5, 0.60, 0.01

def shift_for(diff):
    # logit shift giving the requested marginal difference at this item-difficulty spread
    z = rng.normal(0, SD, 200000); b0 = logit(BASE) * 1.35
    lo, hi = -6.0, 6.0
    for _ in range(50):
        m = (lo + hi) / 2
        if expit(z + b0 + m).mean() - expit(z + b0).mean() < diff: lo = m
        else: hi = m
    return b0, m

def power(n, diff, kind, margin=0.05, sims=1500):
    b0, d = shift_for(diff); hits = 0
    for _ in range(sims):
        z = rng.normal(0, SD, n)
        a = rng.random(n) < expit(z + b0); b = rng.random(n) < expit(z + b0 + d)
        if kind == "sup":
            n10, n01 = (b & ~a).sum(), (a & ~b).sum()
            if n10 + n01 == 0: continue
            stat = (n10 - n01) / np.sqrt(n10 + n01)
            hits += abs(stat) > norm.ppf(1 - ALPHA / 2)
        else:
            dd = b.astype(float) - a.astype(float)
            se = dd.std(ddof=1) / np.sqrt(n) or 1e-9
            hits += (dd.mean() + margin) / se > norm.ppf(1 - ALPHA)
    return hits / sims

def needed(diff, kind):
    for n in [30, 45, 60, 90, 120, 180, 240, 360, 480, 720, 960, 1440, 1920]:
        if power(n, diff, kind) >= 0.9:
            return n
    return ">1920"

tests = [("D1 shared inquiry vs vote (sim +0.28)", 0.28, "sup"),
         ("D3 automatic vs reputation-gated (sim +0.24)", 0.24, "sup"),
         ("D13 Harman gate vs confidence rule, hidden profile (sim +0.52)", 0.52, "sup"),
         ("D8 non-inferior to orchestrator, true diff 0", 0.0, "ni"),
         ("D8 non-inferior to orchestrator, true diff -0.02", -0.02, "ni")]
rows = []
for name, d, kind in tests:
    if kind == "sup":
        out = {f"x{s}": needed(min(d * s, 0.39), kind) for s in (1.0, 0.5, 0.25, 0.15)}
    else:
        out = {"x1.0": needed(d, kind)}
    rows.append(dict(test=name, **out)); print(name, out, flush=True)
w = csv.DictWriter(open("results/power.csv", "w", newline=""), fieldnames=["test", "x1.0", "x0.5", "x0.25", "x0.15"]); w.writeheader(); w.writerows(rows)
