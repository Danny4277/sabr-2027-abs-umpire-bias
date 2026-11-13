"""Download regular-season Statcast pitches and cache them as parquet.

One parquet file is written per (season, month). Files that already exist
are skipped, so an interrupted download can simply be re-run.

Usage::

    python -m sliderlab.data.download --first 2018 --last 2025
"""

from __future__ import annotations

import argparse
import logging
import warnings
from datetime import date
from pathlib import Path

import pandas as pd

from sliderlab import config

log = logging.getLogger(__name__)

#: (month, last day) chunks covering every regular season in the window.
_MONTH_CHUNKS = (
    (3, 15, 3, 31),
    (4, 1, 4, 30),
    (5, 1, 5, 31),
    (6, 1, 6, 30),
    (7, 1, 7, 31),
    (8, 1, 8, 31),
    (9, 1, 9, 30),
    (10, 1, 10, 6),
)


def month_chunks(season: int) -> list[tuple[date, date]]:
    """Return the (start, end) date ranges queried for ``season``."""
    return [
        (date(season, m0, d0), date(season, m1, d1)) for m0, d0, m1, d1 in _MONTH_CHUNKS
    ]


def chunk_path(raw_dir: Path, start: date) -> Path:
    return raw_dir / f"statcast_{start.year}_{start.month:02d}.parquet"


def tidy_raw(df: pd.DataFrame) -> pd.DataFrame:
    """Keep regular-season rows and the project's column subset.

    Columns Statcast did not publish for older seasons (for example
    ``arm_angle``) are added as all-missing so every file shares a schema.
    """
    if df.empty:
        return pd.DataFrame(columns=list(config.RAW_COLUMNS))
    df = df.loc[df["game_type"] == "R"].copy()
    for col in config.RAW_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA
    df = df[list(config.RAW_COLUMNS)]
    df["game_date"] = pd.to_datetime(df["game_date"])
    df = df.drop_duplicates(subset=list(config.PITCH_KEYS))
    # Nullable/object dtypes from the CSV parser do not round-trip cleanly.
    for col in df.columns:
        if col in ("game_date",):
            continue
        if df[col].dtype == object or str(df[col].dtype) in ("string", "str"):
            df[col] = df[col].astype("string")
        else:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.reset_index(drop=True)


def download_season(season: int, raw_dir: Path | None = None) -> list[Path]:
    """Download one season, returning the parquet files that now exist."""
    from pybaseball import statcast  # imported lazily: slow, network-facing

    raw_dir = Path(raw_dir or config.RAW_DIR)
    raw_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for start, end in month_chunks(season):
        path = chunk_path(raw_dir, start)
        if path.exists():
            written.append(path)
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            raw = statcast(start.isoformat(), end.isoformat(), verbose=False)
        tidy = tidy_raw(raw)
        if tidy.empty:
            log.info("%s: no regular-season pitches", path.name)
            continue
        tmp = path.with_suffix(".tmp")
        tidy.to_parquet(tmp, index=False)
        tmp.rename(path)
        log.info("%s: %d pitches", path.name, len(tidy))
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=int, default=config.FIRST_SEASON)
    parser.add_argument("--last", type=int, default=config.LAST_SEASON)
    parser.add_argument("--raw-dir", type=Path, default=config.RAW_DIR)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    for season in range(args.first, args.last + 1):
        download_season(season, args.raw_dir)


if __name__ == "__main__":
    main()
