# siq: simulator for "Shared Inquiry in Networked Agent Teams"

Phase 0 simulator for design draft v1.4 (Friedman & Duede). Stages 1–2: environments, networks,
floor agents with free data sharing, claim sharing and bounded attention, the Zollman replication, and the cascade check.

- Plain-English rules: `SPEC.md`
- Results so far: `STAGE1_RESULTS.md`, `STAGE2_RESULTS.md`, `STAGE3_NOTES.md`, `STAGE3_RESULTS.md`, `STAGE3B_RESULTS.md`, `STAGE5_RESULTS.md`, `STAGE4_NOTES.md`, `MAP_TEST_RESULTS.md`, `CORROBORATION_RESULTS.md`, `REMAINING_SIMS_RESULTS.md`, `results/speed_check.csv`, `results/`
- Run tests: `python3 -m pytest -q tests`
- Reproduce stage 1: `PYTHONPATH=. python3 scripts/stage1_bandit.py` (about 4 minutes),
  `PYTHONPATH=. python3 scripts/stage1_battleship.py 60` and `... 120`, then `scripts/stage1_figures.py`.

Requires Python 3.10+, numpy, networkx, matplotlib, pytest.
- Stage 2: `PYTHONPATH=. python3 scripts/stage2_cascades.py 60` (about 2 minutes), then `scripts/stage2_figures.py`.
- Stage 3: `scripts/stage3_calibrate.py`, then `scripts/stage3_grid.py REGIME LEVEL` for claims/bounded/data × medium/hard (2–3 minutes each), then `scripts/stage3_summary.py` and `scripts/stage3_figures.py`.
- Stage 3b: `scripts/stage3b.py REGIME LEVEL` (under a minute each; needs the stage 3 CSVs).
- Stage 5: `scripts/stage5_tune.py REGIME LEVEL` (about 2 minutes each), then `scripts/stage5_final.py REGIME LEVEL [stress]`.
