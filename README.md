# siq: simulator for "Shared Inquiry in Networked Agent Teams"

Phase 0 simulator for design draft v1.4 (Friedman & Duede). Stage 1: environments, networks,
floor agents with free data sharing, and the Zollman replication.

- Plain-English rules: `SPEC.md`
- Results so far: `STAGE1_RESULTS.md`, `results/`
- Run tests: `python3 -m pytest -q tests`
- Reproduce stage 1: `PYTHONPATH=. python3 scripts/stage1_bandit.py` (about 4 minutes),
  `PYTHONPATH=. python3 scripts/stage1_battleship.py 60` and `... 120`, then `scripts/stage1_figures.py`.

Requires Python 3.10+, numpy, networkx, matplotlib, pytest.
