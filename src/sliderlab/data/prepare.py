"""Turn cached raw Statcast pitches into the shared modelling tables.

Two tables are produced and used by every pilot:

``sliders``
    One row per slider-family pitch with handedness-normalised movement,
    outcome flags, and the pitcher's fastball reference for that season.

``pitcher_seasons``
    One row per pitcher-season with slider characteristics, usage, and
    outcomes.

Usage::

    python -m sliderlab.data.prepare
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from sliderlab import config

log = logging.getLogger(__name__)

SLIDERS_FILE = "sliders.parquet"
PITCHER_SEASONS_FILE = "pitcher_seasons.parquet"


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------
def load_raw(
    seasons=config.SEASONS,
    raw_dir: Path | None = None,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Concatenate the cached monthly parquet files for ``seasons``."""
    raw_dir = Path(raw_dir or config.RAW_DIR)
    frames = []
    for season in seasons:
        files = sorted(raw_dir.glob(f"statcast_{season}_*.parquet"))
        if not files:
            raise FileNotFoundError(
                f"No raw files for {season} in {raw_dir}. "
                "Run `python -m sliderlab.data.download` first."
            )
        frames.extend(pd.read_parquet(f, columns=columns) for f in files)
    return plain_dtypes(pd.concat(frames, ignore_index=True))


def plain_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Replace pandas nullable dtypes with plain NumPy ones.

    The Statcast CSV parser yields nullable ``Int64``/``Float64`` columns,
    which turn into ``object`` arrays inside NumPy and scikit-learn.
    Integer columns without gaps stay ``int64``; everything else numeric
    becomes ``float64`` with NaN, and text becomes ``object``.
    """
    out = df.copy()
    for col in out.columns:
        dtype = out[col].dtype
        if pd.api.types.is_datetime64_any_dtype(dtype):
            continue
        if pd.api.types.is_bool_dtype(dtype) and not out[col].isna().any():
            out[col] = out[col].astype(bool)
        elif pd.api.types.is_integer_dtype(dtype) and not out[col].isna().any():
            out[col] = out[col].astype("int64")
        elif pd.api.types.is_numeric_dtype(dtype):
            out[col] = out[col].astype("float64")
        else:
            out[col] = out[col].astype(object).where(out[col].notna(), None)
    return out


# --------------------------------------------------------------------------
# Pitch-level derived columns
# --------------------------------------------------------------------------
def circular_mean_deg(angles: pd.Series) -> float:
    """Mean of angles in degrees on a 0-360 circle (NaN-safe)."""
    rad = np.deg2rad(angles.dropna().to_numpy(dtype=float))
    if rad.size == 0:
        return np.nan
    return float(np.rad2deg(np.arctan2(np.sin(rad).mean(), np.cos(rad).mean())) % 360)


def add_pitch_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add season, outcome flags, and handedness-normalised geometry.

    Statcast reports horizontal quantities from the catcher's point of view,
    so the same pitch shape has opposite signs for left- and right-handed
    pitchers. The ``*_glove`` / ``*_arm`` columns mirror left-handers so that
    every pitcher looks right-handed: positive ``hb_glove`` is glove-side
    break (the usual slider direction).
    """
    out = df.copy()
    out["season"] = out["game_date"].dt.year.astype("int16")
    hand = np.where(out["p_throws"] == "L", -1.0, 1.0)

    out["hb_glove"] = out["pfx_x"] * 12.0 * hand  # inches
    out["ivb"] = out["pfx_z"] * 12.0  # inches, gravity removed
    out["rel_side_arm"] = -out["release_pos_x"] * hand  # ft, + = arm side
    out["plate_x_glove"] = out["plate_x"] * hand
    # Mirror the clock-face spin axis for left-handers.
    out["spin_axis_norm"] = np.where(
        out["p_throws"] == "L", (360.0 - out["spin_axis"]) % 360.0, out["spin_axis"]
    )

    desc = out["description"]
    out["is_swing"] = desc.isin(config.SWING_DESCRIPTIONS)
    out["is_whiff"] = desc.isin(config.WHIFF_DESCRIPTIONS)
    out["is_called_strike"] = desc.isin(config.CALLED_STRIKE_DESCRIPTIONS)
    out["is_csw"] = out["is_whiff"] | out["is_called_strike"]
    out["in_zone"] = out["zone"].between(1, 9)
    out["is_chase"] = out["is_swing"] & ~out["in_zone"]
    out["is_out_of_zone"] = ~out["in_zone"] & out["zone"].notna()
    out["same_hand"] = out["stand"] == out["p_throws"]
    out["is_slider"] = out["pitch_type"].isin(config.SLIDER_FAMILY)
    return out


# --------------------------------------------------------------------------
# Pitcher-season aggregation
# --------------------------------------------------------------------------
def fastball_reference(pitches: pd.DataFrame) -> pd.DataFrame:
    """Each pitcher-season's most-used fastball: velocity and movement."""
    fb = pitches.loc[pitches["pitch_type"].isin(config.FASTBALL_TYPES)]
    grouped = (
        fb.groupby(["pitcher", "season", "pitch_type"], observed=True)
        .agg(
            n=("release_speed", "size"),
            fb_velo=("release_speed", "mean"),
            fb_hb_glove=("hb_glove", "mean"),
            fb_ivb=("ivb", "mean"),
        )
        .reset_index()
    )
    primary = grouped.sort_values("n", ascending=False).drop_duplicates(
        ["pitcher", "season"]
    )
    return primary.rename(columns={"pitch_type": "fb_type", "n": "fb_n"})[
        ["pitcher", "season", "fb_type", "fb_n", "fb_velo", "fb_hb_glove", "fb_ivb"]
    ]


def build_pitcher_seasons(pitches: pd.DataFrame) -> pd.DataFrame:
    """Aggregate pitch-level rows (all pitch types) to pitcher-seasons."""
    totals = (
        pitches.groupby(["pitcher", "season"])
        .agg(
            n_pitches=("pitch_type", "size"),
            player_name=("player_name", "first"),
            p_throws=("p_throws", "first"),
            age=("age_pit", "median"),
        )
        .reset_index()
    )

    sl = pitches.loc[pitches["is_slider"]]
    keys = ["pitcher", "season"]
    g = sl.groupby(keys)
    agg = g.agg(
        n_sliders=("pitch_type", "size"),
        n_swings=("is_swing", "sum"),
        n_whiffs=("is_whiff", "sum"),
        n_csw=("is_csw", "sum"),
        n_out_of_zone=("is_out_of_zone", "sum"),
        n_chases=("is_chase", "sum"),
        zone_rate=("in_zone", "mean"),
        velo=("release_speed", "mean"),
        spin_rate=("release_spin_rate", "mean"),
        hb_glove=("hb_glove", "mean"),
        ivb=("ivb", "mean"),
        hb_sd=("hb_glove", "std"),
        ivb_sd=("ivb", "std"),
        velo_sd=("release_speed", "std"),
        rel_side_arm=("rel_side_arm", "mean"),
        rel_height=("release_pos_z", "mean"),
        extension=("release_extension", "mean"),
        arm_angle=("arm_angle", "mean"),
        plate_x_glove=("plate_x_glove", "mean"),
        plate_z=("plate_z", "mean"),
        run_exp_mean=("delta_run_exp", "mean"),
        same_hand_share=("same_hand", "mean"),
        sweeper_share=("pitch_type", lambda s: (s == "ST").mean()),
    ).reset_index()
    agg["spin_axis"] = g["spin_axis_norm"].apply(circular_mean_deg).to_numpy()

    contact = sl.loc[sl["description"] == "hit_into_play"]
    xwoba = (
        contact.groupby(keys)["estimated_woba_using_speedangle"]
        .mean()
        .rename("xwobacon")
        .reset_index()
    )

    out = (
        totals.merge(agg, on=keys, how="inner")
        .merge(xwoba, on=keys, how="left")
        .merge(fastball_reference(pitches), on=keys, how="left")
    )
    out["usage"] = out["n_sliders"] / out["n_pitches"]
    out["whiff_rate"] = out["n_whiffs"] / out["n_swings"].replace(0, np.nan)
    out["csw_rate"] = out["n_csw"] / out["n_sliders"]
    out["swstr_rate"] = out["n_whiffs"] / out["n_sliders"]
    out["chase_rate"] = out["n_chases"] / out["n_out_of_zone"].replace(0, np.nan)
    # delta_run_exp is from the batting team's side; flip so higher = better
    # for the pitcher, per 100 sliders.
    out["rv100"] = -100.0 * out["run_exp_mean"]
    out["velo_diff"] = out["fb_velo"] - out["velo"]
    out["hb_diff"] = out["hb_glove"] - out["fb_hb_glove"]
    out["ivb_diff"] = out["fb_ivb"] - out["ivb"]
    out["eligible"] = is_eligible(out)
    return out.drop(columns="run_exp_mean").sort_values(keys).reset_index(drop=True)


def is_eligible(ps: pd.DataFrame) -> pd.Series:
    """Sample-size screen, scaled down for shortened seasons."""
    scale = ps["season"].map(config.SHORT_SEASONS).fillna(1.0)
    return (ps["n_sliders"] >= config.MIN_SLIDERS * scale) & (
        ps["n_swings"] >= config.MIN_SLIDER_SWINGS * scale
    )


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------
def prepare(
    seasons=config.SEASONS,
    raw_dir: Path | None = None,
    out_dir: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build and save both shared tables; returns (sliders, pitcher_seasons)."""
    out_dir = Path(out_dir or config.PROCESSED_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)

    slider_frames, season_frames = [], []
    for season in seasons:  # one season at a time keeps memory modest
        pitches = add_pitch_columns(load_raw([season], raw_dir))
        ps = build_pitcher_seasons(pitches)
        sliders = pitches.loc[pitches["is_slider"]].merge(
            ps[["pitcher", "season", "fb_velo", "fb_hb_glove", "fb_ivb"]],
            on=["pitcher", "season"],
            how="left",
        )
        slider_frames.append(sliders)
        season_frames.append(ps)
        log.info("%d: %d pitches, %d sliders", season, len(pitches), len(sliders))

    sliders = pd.concat(slider_frames, ignore_index=True)
    pitcher_seasons = pd.concat(season_frames, ignore_index=True)
    sliders.to_parquet(out_dir / SLIDERS_FILE, index=False)
    pitcher_seasons.to_parquet(out_dir / PITCHER_SEASONS_FILE, index=False)
    return sliders, pitcher_seasons


def load_sliders(processed_dir: Path | None = None, **kwargs) -> pd.DataFrame:
    path = Path(processed_dir or config.PROCESSED_DIR) / SLIDERS_FILE
    return pd.read_parquet(path, **kwargs)


def load_pitcher_seasons(processed_dir: Path | None = None) -> pd.DataFrame:
    path = Path(processed_dir or config.PROCESSED_DIR) / PITCHER_SEASONS_FILE
    return pd.read_parquet(path)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=int, default=config.FIRST_SEASON)
    parser.add_argument("--last", type=int, default=config.LAST_SEASON)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    sliders, ps = prepare(range(args.first, args.last + 1))
    log.info(
        "saved %d sliders, %d pitcher-seasons (%d eligible)",
        len(sliders),
        len(ps),
        int(ps["eligible"].sum()),
    )


if __name__ == "__main__":
    main()
