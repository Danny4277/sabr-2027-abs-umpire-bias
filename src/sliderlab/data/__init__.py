"""Shared Statcast data pipeline used by all three pilots."""

from __future__ import annotations

import logging

from sliderlab import config

log = logging.getLogger(__name__)


def ensure_data(seasons=config.SEASONS):
    """Return ``(sliders, pitcher_seasons)``, building them if needed.

    The first call on a fresh machine downloads every season from Baseball
    Savant, which takes roughly 20-40 minutes. Later calls read the cached
    parquet files and take a few seconds.
    """
    from sliderlab.data import download, prepare

    sliders_path = config.PROCESSED_DIR / prepare.SLIDERS_FILE
    seasons_path = config.PROCESSED_DIR / prepare.PITCHER_SEASONS_FILE
    if not (sliders_path.exists() and seasons_path.exists()):
        for season in seasons:
            log.info("downloading %d", season)
            download.download_season(season)
        prepare.prepare(seasons)
    return prepare.load_sliders(), prepare.load_pitcher_seasons()
