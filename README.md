# NFL Weekly Game Predictor

Predicts the home team's point margin and win probability for every NFL game, using only
information available before kickoff, and scores the predictions against the Vegas closing line.

This repo is a **guided, built-from-scratch project**. It starts as bare scaffolding and grows one
stage at a time, from raw data ingest through EDA, baselines, classical and advanced models,
deployment on AWS, and live monitoring. The core logic in every stage is written by me (Ben);
the scaffolding, tests, and code review come from a mentor.

> An earlier prototype that was generated end to end is preserved in the git history at commit
> `6bc603a` ("Merge pull request #1"). It is kept only for comparison once my own version
> reaches the same point.

## Status

| Part | Stages | State |
|---|---|---|
| A. Data foundation | 0 Setup · 1 Ingest · 2 Cleaning and validation · 3 EDA | **Stage 1 open** |
| B. Modeling fundamentals | 4 Evaluation harness and baselines · 5 First features and linear models · 6 Experiment tracking · 7 Gradient boosting and tuning · 8 Calibration · 9 Interpretation and error analysis · **P Playoff predictor** | planned |
| C. Advanced modeling | 10 Richer features · 11 Advanced models and ensembles | planned |
| D. Production | 12 Cloud data pipeline · 13 Scheduled scoring and serving · 14 Monitoring · 15 Live season and write-up | planned |

The 2026 season is replayed week by week as a simulated live season, starting from pre-2026 data,
with a playoff predictor as the first milestone. The full plan, with the goal, skills, and "done when" gate of each stage, is in
[docs/ROADMAP.md](docs/ROADMAP.md). How the exercises work is in [docs/LEARNING.md](docs/LEARNING.md).

## Quick start

```bash
uv venv && source .venv/bin/activate     # or python -m venv .venv
uv pip install -e ".[dev]"
pre-commit install
pytest -ra        # "SKIPPED ... TODO" lines are exercises still open
```

## Layout

```
src/nflpred/      the package; one module per stage as it's built
tests/            the spec for each stage (tests/conftest.py turns TODO stubs into skips)
notebooks/        EDA and analysis notebooks
docs/ROADMAP.md   the stage plan
docs/stages/      one guide per stage, written when the stage opens
docs/decisions/   my decision log: every design choice, its alternatives, and why
data/             local data (gitignored, rebuilt by the pipeline)
```
