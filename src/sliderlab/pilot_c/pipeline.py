"""Pilot C: run recommendations and evaluations season by season.

For recommendation season ``t`` every fitted object (outcome models, league
statistics, context weights, unit conversion) uses seasons ``<= t`` only.
Season ``t + 1`` is touched only to evaluate.
"""

from __future__ import annotations

import logging

import pandas as pd

from sliderlab import config
from sliderlab.pilot_b import calibrate, explore
from sliderlab.pilot_b import physics as ph
from sliderlab.pilot_c import outcome as oc
from sliderlab.pilot_c import recommend as rc

log = logging.getLogger(__name__)

DEFAULT_SEASONS = (2021, 2022, 2023, 2024)


def run(
    sliders: pd.DataFrame,
    pitcher_seasons: pd.DataFrame,
    params: ph.FlightParams,
    seasons=DEFAULT_SEASONS,
    constraints: rc.Constraints | None = None,
    flight_fit: tuple[pd.DataFrame, pd.DataFrame] | None = None,
) -> dict:
    """Returns recommendations, retrospective table, and holdout scores.

    ``flight_fit`` is the ``(pitches, fitted)`` pair from
    ``calibrate.fit_full_seasons``; pass it to avoid refitting.
    """
    constraints = constraints or rc.Constraints()
    if flight_fit is None:
        pitches = calibrate.prepare_pitches(sliders)
        flight_fit = calibrate.fit_full_seasons(pitches, params)
    full, fitted = flight_fit
    pitches = full
    profiles = explore.pitcher_profiles(full, fitted)
    frame = oc.model_frame(sliders)
    last_season = int(sliders["season"].max())

    recs, retro, pitch_scores, pitcher_scores, models_by_season = [], [], [], [], {}
    for t in seasons:
        history = frame[frame["season"] <= t]
        models = oc.fit_outcome_models(frame, t)
        weights = oc.context_weights(history)
        slopes = rc.unit_slopes(pitches[pitches["season"] <= t])
        inputs = rc.pitcher_inputs(profiles, pitcher_seasons, t)
        rec = rc.recommend(
            inputs, models, weights, params, slopes, pitcher_seasons, t, constraints
        )
        recs.append(rec)
        models_by_season[t] = models
        log.info("season %d: %d pitchers recommended", t, len(rec))

        if t + 1 <= last_season:
            tab = rc.retrospective_table(rec, pitcher_seasons, t)
            retro.append(rc.add_model_gain(tab, inputs, models, weights))
            scores = oc.evaluate_holdout(frame, models, t + 1)
            pitch_scores.append(scores["pitch"].assign(test_season=t + 1))
            pitcher_scores.append(scores["pitcher"].assign(test_season=t + 1))

    retro_all = pd.concat(retro, ignore_index=True)
    retro_all["is_holdout"] = retro_all["season"] + 1 == config.HOLDOUT_SEASON
    return {
        "recommendations": pd.concat(recs, ignore_index=True),
        "retrospective": retro_all,
        "pitch_scores": pd.concat(pitch_scores, ignore_index=True),
        "pitcher_scores": pd.concat(pitcher_scores, ignore_index=True),
        "models": models_by_season,
        "profiles": profiles,
    }


def benchmark_summary(recs: pd.DataFrame, reach_tolerance: float = 0.5) -> pd.DataFrame:
    """Average model score and reachability of each kind of recommendation."""
    rows = []
    for name, label in (
        ("current", "current slider"),
        ("league", "league-average slider"),
        ("generic", "generic model optimum (no individual constraints)"),
        ("individual", "individualized (physics-constrained)"),
        ("individual_sw", "individualized, ranked by swinging strikes"),
    ):
        gain = recs[f"{name}_xrv100"] - recs["current_xrv100"]
        reach = (
            recs[f"{name}_reach_distance"]
            if f"{name}_reach_distance" in recs
            else pd.Series(0.0, index=recs.index)
        )
        rows.append(
            {
                "recommendation": label,
                "mean_xrv100": recs[f"{name}_xrv100"].mean(),
                "mean_gain_vs_current": gain.mean(),
                "share_better_than_current": (gain > 0).mean(),
                "mean_xswstr": recs[f"{name}_xswstr"].mean(),
                "median_reach_distance_sd": reach.median(),
                "share_reachable": (reach <= reach_tolerance).mean(),
            }
        )
    return pd.DataFrame(rows)
