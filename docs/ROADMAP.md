# Roadmap

Sixteen stages in four parts, plus a playoff-predictor milestone. Each stage starts from what the previous one produced and adds one
layer, the way a real project grows: get the data, understand it, set up honest evaluation, start
with the simplest model that could work, and only then add complexity, then production. Every stage
has a **gate**: a concrete "done when" you can check before moving on.

The problem is fixed from the start: for each game, predict the home team's margin and win
probability before kickoff, and compare against the Vegas closing line. What changes from stage
to stage is how well, and how robustly, you do it.

## Timing: the 2026 season as a simulated live season

The project is run as if it started in August 2026. Development uses only data through the 2025
season (walk-forward on 2015–2025). The 2026 season is then **revealed one week at a time, at your
own pace**: before each week you freeze predictions using only what was known by then, score them
once the week is revealed, refine the model, and move to the next week, until you catch up to the
present. Real live games take over from there.

Two rules make the simulation honest, and both are good interview material:
- **A replay clock.** All data access goes through an "as of season S, week W" view that cannot
  return anything later. Leakage protection lives in the data layer, not in your discipline.
- **A prediction ledger.** Predictions for a week are written once, with the model version and
  the date, and never overwritten. You may refine the model after seeing Week 5, but only Week 6
  onward gets the refined model. That is exactly the constraint you'd have running it for real.

### Milestone: a playoff predictor by Wild Card Weekend

Week 18 is January 9–10, 2027, and Wild Card Weekend follows on January 16–18. Super Bowl LXI is
February 14, 2027. That leaves about three weeks from December 26, so the shortest honest path is:

| Order | Stage | Scope on the fast path |
|---|---|---|
| 1 | 0 Setup, 1 Ingest | full |
| 2 | 2 Cleaning | games table, keys, relocations, the core checks |
| 3 | 3 EDA | three questions: home field, margin distribution, Vegas error |
| 4 | 4 Harness, baselines, replay clock | full: everything after depends on it |
| 5 | 5 Features and linear model | team form plus ridge and logistic |
| 6 | 8 Calibration | margin-to-probability mapping, fitted out of sample |
| 7 | P Playoff predictor | per-game probabilities for Wild Card Weekend, then the bracket simulation |

Each playoff round is a fresh deadline (Divisional January 23–24, Conference January 31, Super
Bowl February 14), so if the bracket simulation isn't ready for Wild Card Weekend, per-game
predictions still are, and the simulation can land a round later. Stages 6, 7, and 9 to 15 wait
until after the playoffs and keep improving the model on the replayed season. **Learning comes
first**: if the deadline would mean skipping the "why" in a stage, let the deadline slip.

---

## Part A: Data foundation

### Stage 0: Setup and repo hygiene
*Mostly provided.* Package layout, `pyproject.toml`, ruff, pre-commit, pytest, and GitHub Actions CI.
- **You:** get it running locally, read every config file, and be able to say what each one does.
- **Interview topics:** why a `src/` layout, why lint and tests in CI from day one, lock files and
  reproducible environments.
- **Gate:** `pytest -ra` runs locally and CI is green on your first PR.

### Stage 1: Ingest (raw layer)
Pull play-by-play and schedules from nflverse into local parquet.
- **You:** season logic, caching and refresh, the column contract, the file layout.
- **Interview topics:** idempotent and incremental loads, raw/bronze layers, schema contracts,
  testing code that calls the network (dependency injection, fakes).
- **Gate:** tests pass; a full ingest from scratch works; a second run downloads only the current
  season; decision-log entries for columns and layout.

### Stage 2: Cleaning and validation
Turn raw play-by-play and schedules into one tidy, trustworthy table of games (and one of
team-games), with automated data-quality checks.
- **You:** grain and keys, joins, team relocations (SD→LAC, STL→LA, OAK→LV), neutral sites,
  postseason handling, missing lines, and a set of checks that fail loudly (row counts, uniqueness,
  null rates, value ranges).
- **Interview topics:** defining the grain of a table, silent join failures and how to catch them,
  data contracts, where validation belongs in a pipeline.
- **Gate:** checks pass on all seasons; you can state every row-count change from raw to clean
  and why it happened.

### Stage 3: Exploratory data analysis
A notebook that answers specific questions, not a tour of every column.
- **You:** how big is home-field advantage, and has it changed (2020 had no crowds)? What does the
  margin distribution look like (key numbers 3 and 7)? How accurate is the Vegas line, and is its
  error roughly normal? How much does last season predict this one? Which play-by-play stats track
  winning?
- **Interview topics:** forming hypotheses before looking, distribution shape and what it implies
  for the loss function, regime changes, and the difference between EDA findings and model
  features.
- **Gate:** a notebook ending in a written "findings and implications for modeling" section of
  five to ten bullets that later stages cite.

---

## Part B: Modeling fundamentals

### Stage 4: Problem framing, evaluation harness, and baselines
Build the yardstick before building any model.
- **You:** the target(s) (margin regression, win classification, or both), a walk-forward split by
  season over 2015–2025, the replay clock and prediction ledger for 2026, the metrics (MAE,
  Brier score, log loss, accuracy, and against-the-spread rate), and
  three baselines: home field only, a simple rating, and the Vegas line.
- **Interview topics:** why random K-fold leaks in time series, choosing metrics that match the
  decision, why a strong benchmark matters more than a high score.
- **Gate:** one command produces a results table for the baselines; a test proves the replay clock
  cannot see past its week; replaying a 2026 week writes ledger entries for the baselines.

### Stage 5: First features and linear models
The simplest features that could work, then a linear model.
- **You:** team form from past games only (season-to-date first, then an exponentially weighted
  version), a leakage test that proves a game never sees its own result, and ridge and logistic
  regression.
- **Interview topics:** target leakage and how to test for it, bias-variance through the smoothing
  window, regularization, feature scaling, and reading coefficients.
- **Gate:** the linear model beats home field only in the harness; the leakage test passes.

### Stage 6: Experiment tracking and a reproducible pipeline
Once you start comparing runs, you need to remember them.
- **You:** MLflow tracking (local), logging parameters, metrics, and artifacts from the harness,
  and a single command that runs ingest → clean → features → evaluate.
- **Interview topics:** reproducibility (data, code, and environment versions), what to log, and
  experiment tracking versus a model registry.
- **Gate:** any number in your results table can be traced to an MLflow run and a git commit.

### Stage 7: Gradient boosting and hyperparameter tuning
- **You:** LightGBM or XGBoost, a tuning loop with time-series cross-validation nested inside the
  walk-forward split, and early stopping.
- **Interview topics:** why boosted trees dominate tabular data, which hyperparameters matter, why
  tuning on the test season is leakage, search strategies (grid, random, Bayesian), and when the
  linear model is still the better choice.
- **Gate:** a tuned model compared against Stage 5 on the same folds, with an honest verdict even
  if it loses.

### Stage 8: Calibration and probabilistic evaluation
- **You:** convert margins to win probabilities, reliability diagrams, Platt scaling versus
  isotonic regression, fitted out of sample.
- **Interview topics:** proper scoring rules, calibration versus sharpness, why accuracy is a poor
  metric for probabilities.
- **Gate:** calibrated probabilities that improve Brier score out of sample, with a reliability
  plot.

### Stage 9: Interpretation and error analysis
- **You:** SHAP for the boosted model, residuals sliced by team, week, spread size, and season,
  and a short write-up of where the model is wrong and why.
- **Interview topics:** global versus local explanations, SHAP's pitfalls with correlated
  features, using error analysis to choose the next feature.
- **Gate:** a write-up naming the two or three biggest failure patterns, which sets the agenda for
  Part C.

### Stage P: Playoff predictor (milestone)
- **You:** win probabilities for each playoff game (what changes: no byes in the data you trained
  on, neutral-site Super Bowl, small samples), then a Monte Carlo simulation of the bracket with
  reseeding, giving each team's odds of reaching each round and winning the Super Bowl.
- **Interview topics:** propagating per-game uncertainty through a tournament, Monte Carlo error
  and how many simulations is enough, why the favorite's title odds are usually lower than people
  expect, and checking the simulation against the market's futures odds.
- **Gate:** predictions frozen in the ledger before each round kicks off, and a post-playoffs
  scorecard against Vegas.

---

## Part C: Advanced modeling

### Stage 10: Richer features
Driven by what Stage 9 found, not by a wish list.
- **Candidates:** starting QB form and QB changes (followed across teams, shrunk toward a prior),
  rest days and travel, injuries, weather, and opponent-adjusted efficiency.
- **Interview topics:** shrinkage and empirical Bayes, feature ablation, the cost of each feature
  in pipeline complexity, and features that are known before kickoff versus ones that only look
  known.
- **Gate:** an ablation table showing what each feature group adds, with the losers removed.

### Stage 11: Advanced models and ensembles
- **Candidates:** an Elo-style rating system written from scratch; a Bayesian hierarchical model
  of team strength (PyMC); a small PyTorch network with team embeddings; and stacking or blending.
- **Interview topics:** when model complexity pays off on about 3,000 games, uncertainty
  estimates, and ensembling versus a single well-tuned model.
- **Gate:** each model evaluated in the same harness; one chosen for production with a written
  reason.

---

## Part D: Production

The cloud work follows the AWS plan in the project files (`roadmap/aws-data-platform-plan.md`):
serverless on Lambda, S3, and EventBridge, kept to about a dollar a month and well under $10.

### Stage 12: Cloud data pipeline
- **You:** a storage abstraction (local and S3), Terraform for the bucket and roles, the pipeline
  in a Lambda container, and data-quality gates from Stage 2 running in the cloud.
- **Interview topics:** why serverless for a 10-minute weekly job, Lambda limits that force a
  container image, least-privilege IAM, and infrastructure as code.
- **Gate:** the full pipeline runs in AWS from a single trigger and writes to S3.

### Stage 13: Scheduled scoring and serving
- **You:** a weekly EventBridge schedule that scores upcoming games, a model registry and
  promotion rule, and a FastAPI endpoint for predictions (Lambda Function URL).
- **Interview topics:** batch versus online inference, model versioning and rollback, and
  deploying from CI with OIDC instead of stored keys.
- **Gate:** next week's predictions appear in S3 and on the endpoint without you touching
  anything.

### Stage 14: Monitoring
- **You:** input drift checks, data-quality alerts, a rolling scorecard against Vegas, alerting
  when the model falls behind, and a small dashboard, all exercised on the replayed 2026 season.
- **Interview topics:** data drift versus concept drift, what to alert on (and what not to),
  retraining triggers, and monitoring when labels arrive a week late.
- **Gate:** the 2026 ledger produces a scorecard, and at least one injected fault (a missing column, a
  shifted feature) is caught by an alert.

### Stage 15: Live season and write-up
- **You:** run the pipeline live through the 2027 season (the 2026 replay is the rehearsal),
  then write the project up: the problem,
  the decisions, the results against Vegas, and what you'd do next.
- **Gate:** a README that leads with the results, an architecture diagram, and a link to the live
  predictions.

---

## How this fits with the other plans

- **Portfolio roadmap** (`roadmap/portfolio-roadmap.md`): this is Project 1. Later projects
  (Statcast, graph ML, predictive maintenance, the analyst agent) reuse the same staged structure
  and the shared stack built here (Polars/DuckDB, MLflow, the AWS pipeline).
- **AI for Manufacturing Robotics learning plan:** runs alongside. The habits built here, such as
  logging, failure taxonomies, evaluation harnesses, and monitoring, are the same ones that plan's
  phases depend on.
