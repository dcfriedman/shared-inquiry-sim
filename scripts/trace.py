"""Print the first rounds of one Battleship run in plain English, so the rules can be checked by eye."""
import numpy as np
from siq import graphs, battleship as bs

p = bs.Params(eps=0.1, n=10, T=4, N=15)
rng = np.random.default_rng(5)
kind = bs.draw_layout(1, rng); prize = int(np.argmax(kind[0] == 2)); decoys = list(np.where(kind[0] == 1)[0])
A = graphs.cycle(15)
alpha = rng.uniform(0, 4, (1, 15, 9)) + 1e-6; beta = rng.uniform(0, 4, (1, 15, 9)) + 1e-6
L = "ABCDEFGHI"
print(f"Layout: Prize in {L[prize]}, Decoys in {L[decoys[0]]} and {L[decoys[1]]}; the rest is open water.")
print("Network: cycle, so agent 0's neighbours are 14 and 1. We follow agents 14, 0 and 1.\n")
for t in range(p.T):
    lead = bs.leads_of(alpha, beta, rng); c = bs.sweep(lead, kind, p, rng)
    print(f"Round {t + 1}")
    for i in (14, 0, 1):
        m = alpha[0, i] / (alpha[0, i] + beta[0, i])
        print(f"  agent {i:>2}: lead {L[lead[0, i]]} (posterior mean {m[lead[0, i]]:.2f}); sweeps {L[lead[0, i]]}, gets {c[0, i]}/10 contacts")
    before = alpha[0, 0].copy(), beta[0, 0].copy()
    bs.share_update(alpha, beta, A, lead, c, p.n)
    da, db = alpha[0, 0] - before[0], beta[0, 0] - before[1]
    ch = ", ".join(f"{L[s]} +{int(da[s])} contacts/+{int(db[s])} misses" for s in range(9) if da[s] + db[s] > 0)
    print(f"  agent 0 updates on its own and neighbours' sweeps: {ch}\n")
