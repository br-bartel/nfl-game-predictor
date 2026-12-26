# Stage 1: Ingest (the raw layer)

**Files:** `src/nflpred/ingest.py` (yours), `src/nflpred/config.py`, `tests/test_ingest.py` (the spec).
**Done when:**
- `pytest tests/test_ingest.py` passes with no TODO skips;
- `python -m nflpred.ingest` builds `data/raw/` from scratch, and a second run downloads only the
  current season;
- you have decision-log entries for (1) which columns you keep, (2) the file layout, and
  (3) the first season;
- you can answer the interview check without notes.

## Why this stage exists

Every later stage reads from what you write here. If ingest is slow, people stop re-running the
pipeline. If it isn't idempotent, two runs give different answers and nobody trusts the numbers.
If it silently drops a column, a feature breaks three stages later and you spend a day finding out
why. Ingest is boring on purpose: its job is to be predictable.

## Explore the source first (30–60 minutes, in a notebook)

Before writing pipeline code, get a feel for what you're pulling. In `notebooks/01_source.ipynb`:

- `nflreadpy.load_pbp(2025)`: how many rows and columns? What's one row (a play)? Find
  `game_id`, `posteam`, `epa`, `success`, `season_type`.
- `nflreadpy.load_schedules([2025])`: one row per game. Find the result, the spread, and the
  columns that tell you who started at QB. What sign convention does `spread_line` use?
  (Check it against a game you remember.)
- How long does one season of play-by-play take to download? Multiply by twelve seasons. That
  number is your argument for caching.

The [nflreadpy docs](https://nflreadpy.nflverse.com) list every loader and its columns.

## Concepts

**Raw (bronze) layer.** Store the source as close to untouched as you can, so later bugs can be
fixed by re-running the transforms instead of re-downloading. You'll clean in Stage 2, not here.
The one transformation worth debating now is *column selection*.

**Idempotency.** Running the job twice with the same input produces the same result. It makes
retries safe, which matters the moment this runs on a schedule in the cloud (Stage 13).

**Incremental loads.** Completed seasons don't change (much); the current season gets new games
every week, and nflverse sometimes corrects recent plays. So: cache what can't change, always
refresh what can. Think about what "can change" really means. Is a season finished the day of the
Super Bowl?

**Schema contracts.** If you select an explicit column list and upstream renames a column, you
want a loud failure now, not a column of nulls in Stage 5. That's what
`test_pbp_missing_column_fails_loudly` pins down.

**Testing code that calls the network.** Tests that download data are slow, flaky, and break when
the source changes. The `loader=` parameter lets the tests pass in a fake. This is dependency
injection at its simplest: a function receives its collaborators instead of reaching out for them.

## Your decisions (write each one in `docs/decisions/`)

1. **Columns:** keep all ~370, or an explicit subset? Consider disk size, schema stability, and
   how often you'll come back to re-ingest when you want a new feature.
2. **File layout:** one parquet file per season (`pbp_2025.parquet`), or Hive-style partitions
   (`pbp/season=2025/part-0.parquet`)? Think ahead to Stage 12, where these files live in S3 and
   get queried by DuckDB and Athena.
3. **First season:** 2015 is the current default. More history means more training rows, but the
   game changed (the 2015 extra-point rule, the 2018 roughing rules, the 2021 17-game season).
   Is old data still representative? You'll test this properly in Stage 4; for now, pick and justify.
4. **Writes:** what happens if the process dies halfway through writing a file? Is a half-written
   parquet file worse than none? (Look up "write to a temp file, then rename".)

## Steps

1. `current_season` and `parse_seasons`, against their tests.
2. `ingest_pbp` with caching and refresh, against the fake-loader tests.
3. `ingest_schedules`.
4. Set `PBP_COLUMNS` (or decide on `None`) and run the real thing: `python -m nflpred.ingest`.
5. Check the output: rows per season, file sizes, and the time of a cold run against a warm run.
   Put those numbers in your decision log.

## Hints (open only when stuck)

<details><summary>current_season</summary>

The season is named for the year it starts in. Which months belong to the *previous* year's
season? Is there a clean month cutoff that also handles the offseason?
</details>

<details><summary>parse_seasons</summary>

`str.partition("-")` splits "2019-2021" into three parts and leaves the third empty for "2024".
Wrap `int(...)` so a bad spec raises `ValueError` with a useful message, not a traceback from
deep inside.
</details>

<details><summary>caching in ingest_pbp</summary>

The simplest cache is "does the file for this season already exist?" What's the weakness of that
check? (Hint: a half-written file from a crash also "exists".) The tests don't require you to
handle it, but your decision log should say how you'd handle it.
</details>

<details><summary>the default loader</summary>

`loader = loader or nfl.load_pbp`. Import nflreadpy inside the module as usual; the tests never
reach that line because they always pass a fake.
</details>

## Interview check

- Why cache completed seasons but always refresh the current one? What could go wrong with that
  rule in February?
- What does "idempotent" mean, and why does it matter more once a job runs on a schedule?
- Why might you deliberately *not* keep every column? Why might you keep them all?
- How do you test code whose job is to call an external API?
- Your ingest job crashes halfway through. What state is the data in, and what happens on the
  next run?
