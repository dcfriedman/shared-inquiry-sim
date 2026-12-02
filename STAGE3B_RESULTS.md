# Stage 3b: matched-volume controls, shared verdicts, and Mutual Responsiveness dividing sectors

Decisions (Dan, 2 December 2026): under MR a neighbour's completed hearing counts as partial scrutiny (ρ = 0.5 hearing
units per neighbour who has heard the sector); under free data sharing MR may move any sweep, dividing the agent's three
most plausible sectors among partners; both matched-volume controls built. Data: `results/stage3b_*.csv`. 500 runs per cell;
calibration runs, untuned rivals.

Note on the second control: random hearing matched to standing's volume collapses into standing itself, since standing
already hears every partner. The meaningful test of "is standing just hearing more?" is **matched random exploration**:
random off-lead sweeps at standing's volume, with no claims owed anything. That is what `explore@standing` is.

## Team answer correct (Decoy lock-in), complete graph
| | claims, medium | claims, hard | bounded, medium | bounded, hard | free data, medium | free data, hard |
|---|---|---|---|---|---|---|
| pooled | 0.73 (0.16) | 0.75 (0.20) | 0.81 (0.14) | 0.85 (0.10) | 0.93 (0.06) | 0.81 (0.18) |
| earned hearing | 0.72 (0.20) | 0.72 (0.22) | 0.91 (0.07) | 0.91 (0.08) | — | — |
| random hearing at earned's volume | 0.76 (0.16) | 0.73 (0.19) | 0.90 (0.07) | 0.84 (0.11) | — | — |
| random exploration at standing's volume | 0.70 (0.26) | 0.75 (0.21) | 0.90 (0.08) | 0.85 (0.12) | 0.97 (0.03) | 0.91 (0.08) |
| standing | **1.00 (0.00)** | **0.97 (0.00)** | **1.00 (0.00)** | **0.99 (0.00)** | 0.94 (0.06) | 0.86 (0.14) |
| pooled + MR (new) | 0.70 (0.17) | 0.70 (0.23) | 0.83 (0.12) | 0.81 (0.15) | **1.00 (0.00)** | **1.00 (0.00)** |
| standing + MR (new) | 0.97 (0.00) | 0.90 (0.00) | **1.00 (0.00)** | **0.99 (0.00)** | **1.00 (0.00)** | **1.00 (0.00)** |

## What it shows
1. **Standing's edge is not just volume.** Random exploration at standing's volume does no better than pooling under the
   bottlenecks (complete graph, claims, medium: 0.70 vs standing 1.00). Whose claims get checked matters, not how many
   sweeps go off-lead. (Smarter individualists, H3, still to come.)
2. **Earned hearing is no better than random hearing at the same volume** (0.72 vs 0.76): the H4 pattern, now with
   volumes matched.
3. **Shared verdicts give MR a job under the bottlenecks, at a price.** Hearing sweeps fall by about a third (complete,
   claims, medium: 0.087 vs 0.127 per agent-round), and accuracy holds under bounded attention (1.00, 0.99), but drops under
   claim sharing (0.97 vs 1.00 medium; 0.90 vs 0.97 hard). So MR makes standing cheaper, sometimes at some cost in accuracy.
4. **Under free data sharing, dividing sectors is decisive.** MR alone removes the density penalty entirely (complete, hard:
   pooled 0.81 → pooled + MR 1.00), where standing is nearly idle (0.86). This is a division-of-labor effect, so the central
   scheduler (H5) is its natural rival.
5. **The two conditions have different domains.** Standing does the work where uptake is bottlenecked; MR does it where data
   flows freely. Within a regime they are not complementary in accuracy (H6 as stated fails), but each covers the other's
   weak spot, and together they are at or near the best everywhere. Whether that is the right reading of "shared inquiry is
   a unity" is a question for the paper.
