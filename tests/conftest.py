"""Synthetic fixtures: the test suite never touches the network."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from sliderlab.pilot_b import physics as ph


@pytest.fixture
def rng():
    return np.random.default_rng(0)


def make_pitcher_seasons(rng, n_pitchers=120, seasons=range(2018, 2026)):
    """Pitcher-seasons with a persistent talent level plus noise."""
    rows = []
    for pid in range(n_pitchers):
        talent = rng.normal(0.34, 0.05)
        velo = rng.normal(85, 2.5)
        for season in seasons:
            n_swings = int(rng.integers(120, 400))
            whiffs = rng.binomial(n_swings, np.clip(talent, 0.05, 0.9))
            n_sliders = n_swings * 2
            rows.append(
                {
                    "pitcher": pid,
                    "player_name": f"P{pid}",
                    "season": season,
                    "p_throws": "R",
                    "n_pitches": n_sliders * 3,
                    "n_sliders": n_sliders,
                    "n_swings": n_swings,
                    "whiff_rate": whiffs / n_swings,
                    "csw_rate": rng.normal(0.3, 0.03),
                    "swstr_rate": whiffs / n_sliders,
                    "chase_rate": rng.normal(0.32, 0.04),
                    "zone_rate": rng.normal(0.45, 0.04),
                    "rv100": rng.normal(0.5, 1.0),
                    "xwobacon": rng.normal(0.35, 0.04),
                    "age": 25 + season - 2018,
                    "velo": velo + rng.normal(0, 0.4),
                    "spin_rate": rng.normal(2400, 150),
                    "hb_glove": rng.normal(6, 3),
                    "ivb": rng.normal(1.5, 3),
                    "spin_axis": rng.uniform(60, 160),
                    "usage": rng.uniform(0.15, 0.5),
                    "hb_sd": 2.0,
                    "ivb_sd": 2.0,
                    "velo_sd": 1.0,
                    "rel_side_arm": 2.0,
                    "rel_height": 5.8,
                    "extension": 6.3,
                    "fb_velo": velo + 9,
                    "fb_hb_glove": -7.0,
                    "fb_ivb": 15.0,
                    "velo_diff": 9.0,
                    "hb_diff": 13.0,
                    "ivb_diff": 13.5,
                    "sweeper_share": 0.0,
                    "eligible": True,
                }
            )
    return pd.DataFrame(rows)


@pytest.fixture
def pitcher_seasons(rng):
    return make_pitcher_seasons(rng)


def make_flight_pitches(rng, groups, params=None, noise=0.0):
    """Pitches whose Statcast-style fit comes from the flight model itself.

    ``groups`` is a list of (pitcher, season, efficiency, axis_offset, n).
    """
    params = params or ph.FlightParams()
    frames = []
    for pitcher, season, eff, offset, n in groups:
        velo = rng.normal(85, 1.0, n)
        v0 = ph.typical_release_velocity(
            velo, rng.normal(0.02, 0.005, n), rng.normal(-0.03, 0.005, n)
        )
        spin = rng.normal(2500, 80, n)
        axis = rng.normal(110, 12, n)
        _, v_fit, a_fit = ph.predict_movement(
            v0, spin, axis, eff, offset, params=params, return_fit=True
        )
        a_fit = a_fit + rng.normal(0, noise, a_fit.shape)
        frames.append(
            pd.DataFrame(
                {
                    "pitcher": pitcher,
                    "season": season,
                    "p_throws": "R",
                    "player_name": f"P{pitcher}",
                    "game_date": pd.Timestamp(season, 4, 1)
                    + pd.to_timedelta(np.arange(n) // 20, unit="D"),
                    "game_pk": np.arange(n) // 20,
                    "at_bat_number": np.arange(n) % 20,
                    "pitch_number": 1,
                    "vx0": v_fit[:, 0],
                    "vy0": v_fit[:, 1],
                    "vz0": v_fit[:, 2],
                    "ax": a_fit[:, 0],
                    "ay": a_fit[:, 1],
                    "az": a_fit[:, 2],
                    "release_speed": velo,
                    "release_spin_rate": spin,
                    "spin_axis": axis,
                    "spin_axis_norm": axis,
                    "home_team": "NYY",
                }
            )
        )
    return pd.concat(frames, ignore_index=True)
