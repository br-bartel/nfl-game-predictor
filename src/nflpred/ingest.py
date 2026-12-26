"""Stage 1: pull raw data from nflverse into a local raw layer.

Run:  python -m nflpred.ingest [--seasons 2015-2026]

Read docs/stages/01-ingest.md before you start. The tests in tests/test_ingest.py are
the spec. Everything marked TODO(you) is yours; the signatures are a suggested
contract, and you may change them if you can defend the change (update the tests too).

Design note on `loader=`: the network call is passed in as a parameter (dependency
injection) so tests can hand in a fake and never touch the internet. That's the
whole reason it's a parameter instead of a direct `nfl.load_pbp(...)` call.
"""

from __future__ import annotations

import argparse
import datetime as dt
from collections.abc import Callable, Iterable
from pathlib import Path

import polars as pl

from nflpred.config import RAW

# A loader takes a list of seasons and returns a Polars DataFrame,
# like nflreadpy.load_pbp / nflreadpy.load_schedules.
Loader = Callable[[list[int]], pl.DataFrame]

# TODO(you): decide which play-by-play columns the raw layer keeps (the source has ~370).
# Keeping all of them is a valid choice too. Either way, write down why in your decision log.
PBP_COLUMNS: list[str] | None = None


def current_season(today: dt.date | None = None) -> int:
    """Return the NFL season that `today` belongs to.

    Watch the boundary: a playoff game in January 2027 belongs to the 2026 season.
    """
    raise NotImplementedError("TODO(you)")


def parse_seasons(spec: str | None, today: dt.date | None = None) -> list[int]:
    """Turn a CLI spec into a sorted list of seasons.

    "2019-2021" -> [2019, 2020, 2021]; "2024" -> [2024];
    None -> every season from FIRST_SEASON through current_season(today).
    Reject nonsense (end before start, seasons in the future) with a ValueError.
    """
    raise NotImplementedError("TODO(you)")


def ingest_pbp(
    seasons: Iterable[int],
    out_dir: Path = RAW / "pbp",
    refresh: Iterable[int] = (),
    loader: Loader | None = None,
    columns: list[str] | None = PBP_COLUMNS,
) -> list[Path]:
    """Write play-by-play for each season to `out_dir` and return the paths written or kept.

    Contract the tests check:
    - A season that is already on disk is NOT downloaded again, unless it is in `refresh`.
    - Running twice with the same arguments leaves the same data on disk (idempotent).
    - If `columns` is given, only those columns are written; a missing column is an error,
      not a silent skip.
    - Every returned path is readable with pl.read_parquet and holds only its own season(s).

    The file layout (one file per season, hive partitions, ...) is your call.
    If `loader` is None, use nflreadpy.load_pbp.
    """
    raise NotImplementedError("TODO(you)")


def ingest_schedules(
    seasons: Iterable[int],
    out_dir: Path = RAW,
    loader: Loader | None = None,
) -> Path:
    """Write the schedule (games, results, and Vegas lines) for `seasons`; return the path.

    The schedule is small. Decide whether caching it is worth the complexity.
    If `loader` is None, use nflreadpy.load_schedules.
    """
    raise NotImplementedError("TODO(you)")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seasons", help="e.g. 2015-2026 or 2026 (default: all)")
    args = parser.parse_args(argv)
    seasons = parse_seasons(args.seasons)
    # TODO(you): which seasons should always be refreshed, and why?
    ingest_pbp(seasons, refresh=[current_season()])
    ingest_schedules(seasons)


if __name__ == "__main__":
    main()
