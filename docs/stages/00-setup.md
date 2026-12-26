# Stage 0: Setup and repo hygiene

**Provided:** everything in this stage. **Your job:** understand it well enough to defend it.
**Done when:** `pytest -ra` runs locally, `pre-commit` runs on commit, and CI is green on your
first PR.

## Do

1. Create an environment and install: `uv venv && source .venv/bin/activate && uv pip install -e ".[dev]"`.
2. `pre-commit install`, then `pytest -ra`. You should see no failures, with every Stage 1
   test listed as `SKIPPED ... TODO`.
3. Read each of these and write one sentence on what it does and why it's there:
   `pyproject.toml`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `tests/conftest.py`.

## Interview check

- Why put the package under `src/` instead of at the repo root?
- What's the difference between `ruff check` and `ruff format`, and why run them in pre-commit
  *and* CI?
- `tests/conftest.py` turns `NotImplementedError` into a skip. What's the benefit, and what's the
  risk if you forgot it was there on a real team?
- `pyproject.toml` pins lower bounds (`polars>=1.0`) but no lock file. When does that bite you, and
  what would you add? (Look up `uv lock`.)
