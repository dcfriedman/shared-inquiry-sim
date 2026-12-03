"""Anchor the claim weight kappa to advice-taking data (judge-advisor studies: people move about 20-30% toward one
advisor's estimate; 50% would be equal weighting). In the model, one neighbour's standing claim at coarse confidence c
contributes, at steady state, P = kappa * c / (1 - delta) pseudo-observations about the claimed sector. Weight of advice
WOA = P / (P + E), where E is the hearer's own evidence about that sector (prior 2 plus its own pings there).
Two reference values of E at round t: the average own evidence per sector (n t / S + 2), and the evidence on its own lead
(n t + 2), which bracket the realistic range. Output: the kappa implied by each WOA."""
import csv
n, S, delta = 5, 9, 0.9
rows = []
for t in [10, 20, 40]:
    for c in [2 / 3, 1.0]:
        for woa in [0.2, 0.3, 0.5]:
            out = {}
            for lab, E in [("per-sector", n * t / S + 2), ("own lead", n * t + 2)]:
                P = woa / (1 - woa) * E
                out[lab] = P * (1 - delta) / c
            rows.append(dict(round=t, conf=round(c, 2), woa=woa, kappa_low=round(out["per-sector"], 2), kappa_high=round(out["own lead"], 2)))
            print(f"round {t:>2} conf {c:.2f} WOA {woa:.1f}: kappa {out['per-sector']:.2f} - {out['own lead']:.2f}")
w = csv.DictWriter(open("results/kappa_anchor.csv", "w", newline=""), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
