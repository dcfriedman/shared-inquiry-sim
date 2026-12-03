# The map test: does the realistic updater need knowledge no real inquirer has?

Question (Dan, 2 December 2026): standing works from local information (I owe a hearing to the people I inquire with and
check what they say). The realistic sophisticated updater infers which claims are echoes from a map of who listens to whom.
If its map is partial or wrong, the network changes, or the network is bigger, does it degrade while standing does not?

Design: claim sharing; medium and hard levels; random-8 graphs (5 draws, 600 runs per cell); fresh seeds; tuned parameters
from stage 5. The realistic updater discounts a partner's claim by how many of that partner's neighbours (on its map) claimed
the same sector the round before. Conditions: true map; half or a quarter of the true links known; no map; half the map wrong
(half the true links dropped, as many false links added); the actual network redrawn every 10 rounds while the map stays the
initial one; 30 agents with the true map and with half of it. Run at the calibrated echo strength (κ = 2) and with stronger
echoes (κ = 4). Data: `results/map_test_kappa2.csv`, `results/map_test_kappa4.csv`. Figure: `results/map_test.png`.

## Team answer correct, medium level (median rounds to a right answer)
| | standing | shared inquiry | idealized updater | realistic updater | pooled |
|---|---|---|---|---|---|
| κ = 2, true map | 1.00 (19) | 0.99 (14) | 1.00 (9) | 1.00 (15) | 0.82 (6) |
| κ = 2, half the links known | 1.00 | 0.99 | 1.00 | 0.98 | 0.82 |
| κ = 2, a quarter known | 1.00 | 0.99 | 1.00 | **0.90** | 0.82 |
| κ = 2, no map | 1.00 | 0.99 | 1.00 | **0.82** | 0.82 |
| κ = 4, true map | 0.99 (33) | 0.99 (19) | 1.00 (10) | 0.99 (21) | 0.63 (6) |
| κ = 4, half the links known | 0.99 | 0.99 | 1.00 | **0.86** | 0.63 |
| κ = 4, a quarter known | 0.99 | 0.99 | 1.00 | **0.64** | 0.63 |
| κ = 4, half the map wrong | 0.99 | 0.99 | 1.00 | 0.97 (28) | 0.63 |
| κ = 4, network rewires | 0.99 | 0.99 | 1.00 | 0.99 (26) | 0.65 |
| κ = 4, 30 agents, half known | 0.99 | 1.00 | 1.00 | 0.96 | 0.83 |

The hard level shows the same pattern (κ = 4: half known 0.92, a quarter 0.80, against standing 0.98).

## What it shows
1. **The prediction holds for the map-using updater.** As its knowledge of the network falls, the realistic updater slides
   down to vote-counting (with no map it is pooling), while standing and shared inquiry stay at 0.99–1.00, because they never
   needed the map. With strong echoes the gap is large: 0.86 vs 0.99 knowing half the links, 0.64 vs 0.99 knowing a quarter.
2. **A wrong or changing map mostly costs time, not accuracy.** False links and rewiring leave the realistic updater close
   to standing in accuracy (0.97–0.99), but slower to a right answer (26–34 rounds against shared inquiry's 18–19).
3. **The idealized updater is untouched, and this is the limit of the result.** It never used a map: it counts a sector once
   however many partners claim it, which is itself a purely local rule. It ties standing everywhere and is faster. So the
   map test vindicates the ecological-rationality argument against an individualist who must model the network, but not
   against a blunter individualist heuristic ("count agreement once"). That heuristic works here because discarding
   corroboration costs nothing when each agent can always gather enough evidence itself (and, under split evidence, because
   the settling norm brings the evidence in).

## Implication for the paper
The defensible claim: shared inquiry gets, by a norm finite agents can follow with local information, what an individualist
gets only by modelling the network; when that model is partial, the individualist falls back toward vote-counting. The
remaining individualist rival is the blunt "count agreement once" heuristic. The next discriminating test is where that
heuristic should fail: where genuine independent corroboration is needed and cannot be replaced by gathering one's own
evidence (thin individual evidence; many weakly informed agents).
