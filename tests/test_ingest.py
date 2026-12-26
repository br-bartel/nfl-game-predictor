"""Spec for Stage 1 (ingest). No network: every test uses a fake loader."""

import datetime as dt

import polars as pl
import pytest

from nflpred import ingest


class FakeLoader:
    """Stands in for nflreadpy. Records which seasons were requested."""

    def __init__(self):
        self.calls: list[list[int]] = []

    def __call__(self, seasons):
        seasons = list(seasons) if not isinstance(seasons, int) else [seasons]
        self.calls.append(seasons)
        return pl.DataFrame(
            {
                "game_id": [f"{s}_01_AAA_BBB" for s in seasons for _ in range(3)],
                "season": [s for s in seasons for _ in range(3)],
                "epa": [0.1, -0.2, 0.3] * len(seasons),
                "extra": ["x", "y", "z"] * len(seasons),
            }
        )

    @property
    def seasons_requested(self) -> list[int]:
        return sorted(s for call in self.calls for s in call)


# --- current_season / parse_seasons -----------------------------------------------


@pytest.mark.parametrize(
    "today, expected",
    [
        (dt.date(2026, 9, 10), 2026),  # opening week
        (dt.date(2026, 12, 26), 2026),
        (dt.date(2027, 1, 15), 2026),  # playoffs belong to the prior season
        (dt.date(2027, 2, 10), 2026),  # Super Bowl
        (dt.date(2027, 6, 1), 2026),  # offseason: the latest season is still 2026
    ],
)
def test_current_season(today, expected):
    assert ingest.current_season(today) == expected


def test_parse_seasons_range_and_single():
    today = dt.date(2026, 12, 26)
    assert ingest.parse_seasons("2019-2021", today) == [2019, 2020, 2021]
    assert ingest.parse_seasons("2024", today) == [2024]


def test_parse_seasons_default_runs_through_current():
    seasons = ingest.parse_seasons(None, dt.date(2026, 12, 26))
    assert seasons[-1] == 2026
    assert seasons == sorted(seasons)


@pytest.mark.parametrize("spec", ["2022-2019", "2030", "abc"])
def test_parse_seasons_rejects_nonsense(spec):
    with pytest.raises(ValueError):
        ingest.parse_seasons(spec, dt.date(2026, 12, 26))


# --- ingest_pbp ----------------------------------------------------------------------


def _read_all(paths):
    return pl.concat([pl.read_parquet(p) for p in paths], how="diagonal")


def test_pbp_writes_each_season(tmp_path):
    loader = FakeLoader()
    paths = ingest.ingest_pbp([2020, 2021], out_dir=tmp_path, loader=loader, columns=None)
    df = _read_all(paths)
    assert sorted(df["season"].unique().to_list()) == [2020, 2021]
    assert df.height == 6


def test_pbp_skips_cached_seasons(tmp_path):
    loader = FakeLoader()
    ingest.ingest_pbp([2020, 2021], out_dir=tmp_path, loader=loader, columns=None)
    loader.calls.clear()
    ingest.ingest_pbp([2020, 2021, 2022], out_dir=tmp_path, loader=loader, columns=None)
    assert loader.seasons_requested == [2022]


def test_pbp_refresh_redownloads(tmp_path):
    loader = FakeLoader()
    ingest.ingest_pbp([2020, 2021], out_dir=tmp_path, loader=loader, columns=None)
    loader.calls.clear()
    ingest.ingest_pbp([2020, 2021], out_dir=tmp_path, refresh=[2021], loader=loader, columns=None)
    assert loader.seasons_requested == [2021]


def test_pbp_is_idempotent(tmp_path):
    loader = FakeLoader()
    first = _read_all(ingest.ingest_pbp([2020], out_dir=tmp_path, loader=loader, columns=None))
    second = _read_all(
        ingest.ingest_pbp([2020], out_dir=tmp_path, refresh=[2020], loader=loader, columns=None)
    )
    assert first.sort("game_id", "epa").equals(second.sort("game_id", "epa"))


def test_pbp_keeps_only_requested_columns(tmp_path):
    paths = ingest.ingest_pbp(
        [2020], out_dir=tmp_path, loader=FakeLoader(), columns=["game_id", "season", "epa"]
    )
    assert set(_read_all(paths).columns) <= {"game_id", "season", "epa"}
    assert "extra" not in _read_all(paths).columns


def test_pbp_missing_column_fails_loudly(tmp_path):
    # Polars raises ColumnNotFoundError; raising your own KeyError/ValueError is fine too.
    with pytest.raises((pl.exceptions.ColumnNotFoundError, KeyError, ValueError)):
        ingest.ingest_pbp(
            [2020], out_dir=tmp_path, loader=FakeLoader(), columns=["game_id", "not_a_column"]
        )


# --- ingest_schedules ----------------------------------------------------------------


def test_schedules_written_and_readable(tmp_path):
    path = ingest.ingest_schedules([2020, 2021], out_dir=tmp_path, loader=FakeLoader())
    df = pl.read_parquet(path)
    assert sorted(df["season"].unique().to_list()) == [2020, 2021]
