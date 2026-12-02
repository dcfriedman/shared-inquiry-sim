import csv, glob
rows = []
for f in sorted(glob.glob("results/stage3_*_*.csv")):
    if "calibration" in f: continue
    rows += list(csv.DictReader(open(f)))
G = ["cycle", "random4", "teams", "random8", "complete"]
def cell(**k):
    m = [r for r in rows if all(str(r[a]) == str(b) for a, b in k.items())]
    return m
for regime in ["claims", "bounded", "data"]:
    for level in ["medium", "hard"]:
        for rel in (["equal", "mixed"] if regime != "data" else ["equal"]):
            sub = cell(regime=regime, level=level, reliability=rel)
            if not sub: continue
            print(f"\n== {regime} / {level} / {rel} reliability  (isolated vote {float(sub[0]['iso_vote']):.2f}, one agent {float(sub[0]['iso_one']):.2f})")
            print("   team correct (Decoy lock-in):     " + "      ".join(G))
            for do in ["pooled", "reputation", "earned", "random", "standing"]:
                for mr in ["False", "True"]:
                    rr = {r["graph"]: r for r in sub if r["do"] == do and r["mr"] == mr}
                    if not rr: continue
                    lab = f"{do}{' +MR' if mr == 'True' else ''}"
                    print(f"   {lab:16} " + "  ".join(f"{float(rr[g]['team']):.2f}({float(rr[g]['lock']):.2f})" for g in G))
