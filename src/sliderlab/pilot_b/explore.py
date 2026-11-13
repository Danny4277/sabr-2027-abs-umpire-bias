"""Pilot B: search release conditions for plausible but unusual sliders.

Everything here is expressed for a right-handed pitcher; left-handers are
mirrored first. Horizontal movement is positive toward the glove side.

A candidate is a combination of velocity, spin rate, spin axis, and spin
efficiency. It is

* **plausible** if that combination sits inside the cloud of release
  conditions pitchers have actually produced (each value inside the
  observed range *and* the combination inside the joint 95% region), and
* **distinct** if the movement it produces is farther from its nearest
  existing slider profiles than almost any existing profile is from its own
  neighbours.

Nothing here says how to throw a candidate. Grip and seam orientation are
not in public Statcast data.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import chi2

from sliderlab.pilot_b import physics as ph

INPUTS = ["velo", "spin_rate", "axis_centered", "efficiency"]
PROFILE_SPACE = ["velo", "hb", "ivb"]


def _wrap(deg):
    return (np.asarray(deg, float) + 180.0) % 360.0 - 180.0


def pitcher_profiles(pitches: pd.DataFrame, fitted: pd.DataFrame) -> pd.DataFrame:
    """One right-hander-normalised profile per pitcher-season.

    ``pitches`` is the frame returned by ``calibrate.prepare_pitches``.
    """
    hand = np.where(pitches["p_throws"] == "L", -1.0, 1.0)
    df = pitches.assign(
        hb=pitches["obs_x"] * hand,
        vx_ratio=pitches["vx0"] * hand / pitches["vy0"].abs(),
        vz_ratio=pitches["vz0"] / pitches["vy0"].abs(),
        ax_sin=np.sin(np.deg2rad(pitches["spin_axis_norm"])),
        ax_cos=np.cos(np.deg2rad(pitches["spin_axis_norm"])),
    )
    prof = (
        df.groupby(["pitcher", "season"])
        .agg(
            player_name=("player_name", "first"),
            p_throws=("p_throws", "first"),
            n=("hb", "size"),
            velo=("release_speed", "mean"),
            spin_rate=("release_spin_rate", "mean"),
            hb=("hb", "mean"),
            ivb=("obs_z", "mean"),
            vx_ratio=("vx_ratio", "mean"),
            vz_ratio=("vz_ratio", "mean"),
            ax_sin=("ax_sin", "mean"),
            ax_cos=("ax_cos", "mean"),
        )
        .reset_index()
    )
    prof["spin_axis"] = np.rad2deg(np.arctan2(prof["ax_sin"], prof["ax_cos"])) % 360
    prof = prof.merge(
        fitted[["pitcher", "season", "eff_m2", "offset_m2"]], on=["pitcher", "season"]
    )
    sign = np.where(prof["p_throws"] == "L", -1.0, 1.0)
    prof["efficiency"] = prof["eff_m2"]
    prof["axis_offset"] = prof["offset_m2"] * sign  # mirroring flips rotations
    return prof.drop(columns=["ax_sin", "ax_cos", "eff_m2", "offset_m2"])


def axis_centre(profiles: pd.DataFrame) -> float:
    rad = np.deg2rad(profiles["spin_axis"])
    return float(np.rad2deg(np.arctan2(np.sin(rad).mean(), np.cos(rad).mean())) % 360)


def candidate_grid(
    profiles: pd.DataFrame, n_velo=13, n_spin=10, n_axis=25, n_eff=16, lo=1.0, hi=99.0
) -> pd.DataFrame:
    """Grid over the observed 1st-99th percentile of each release input."""
    centre = axis_centre(profiles)
    centred = _wrap(profiles["spin_axis"] - centre)

    def span(values, n):
        return np.linspace(*np.percentile(values, [lo, hi]), n)

    grids = np.meshgrid(
        span(profiles["velo"], n_velo),
        span(profiles["spin_rate"], n_spin),
        span(centred, n_axis),
        span(profiles["efficiency"], n_eff),
        indexing="ij",
    )
    grid = pd.DataFrame({k: g.ravel() for k, g in zip(INPUTS, grids, strict=True)})
    grid["spin_axis"] = (grid["axis_centered"] + centre) % 360.0
    return grid


def simulate_candidates(
    grid: pd.DataFrame, profiles: pd.DataFrame, params: ph.FlightParams
) -> pd.DataFrame:
    """Movement of each candidate at league-typical release direction."""
    v0 = ph.typical_release_velocity(
        grid["velo"].to_numpy(),
        profiles["vx_ratio"].median(),
        profiles["vz_ratio"].median(),
    )
    move = ph.predict_movement(
        v0,
        grid["spin_rate"].to_numpy(),
        grid["spin_axis"].to_numpy(),
        grid["efficiency"].to_numpy(),
        profiles["axis_offset"].median(),
        params=params,
    )
    out = grid.copy()
    out["hb"], out["ivb"] = move[:, 0], move[:, 1]
    return out


def plausibility(
    candidates: pd.DataFrame, profiles: pd.DataFrame, level: float = 0.95
) -> pd.Series:
    """Mahalanobis distance of each candidate's inputs from observed ones."""
    obs = profiles.assign(
        axis_centered=_wrap(profiles["spin_axis"] - axis_centre(profiles))
    )[INPUTS].to_numpy()
    mean = obs.mean(axis=0)
    inv = np.linalg.inv(np.cov(obs, rowvar=False))
    delta = candidates[INPUTS].to_numpy() - mean
    d2 = np.einsum("ij,jk,ik->i", delta, inv, delta)
    return pd.Series(d2 <= chi2.ppf(level, len(INPUTS)), index=candidates.index)


def _scaled(frame: pd.DataFrame, scale: np.ndarray) -> np.ndarray:
    return frame[PROFILE_SPACE].to_numpy() / scale


def novelty(candidates: pd.DataFrame, profiles: pd.DataFrame, k: int = 5):
    """Mean distance to the ``k`` nearest existing profiles.

    Distances are in standard-deviation units of (velocity, horizontal
    movement, vertical movement). Returns the candidate scores and the
    threshold: the 99th percentile of the same statistic among existing
    profiles, each measured against the others.
    """
    scale = profiles[PROFILE_SPACE].std().to_numpy()
    tree = cKDTree(_scaled(profiles, scale))
    cand, _ = tree.query(_scaled(candidates, scale), k=k)
    own, _ = tree.query(_scaled(profiles, scale), k=k + 1)  # drop self-match
    threshold = float(np.percentile(own[:, 1:].mean(axis=1), 99))
    return pd.Series(cand.mean(axis=1), index=candidates.index), threshold


def select_distinct(
    candidates: pd.DataFrame,
    profiles: pd.DataFrame,
    n: int = 8,
    min_separation: float = 1.0,
) -> pd.DataFrame:
    """Greedily pick the most novel candidates that also differ from each other."""
    scale = profiles[PROFILE_SPACE].std().to_numpy()
    ranked = candidates.sort_values("novelty", ascending=False)
    chosen, points = [], []
    for idx, row in ranked.iterrows():
        point = row[PROFILE_SPACE].to_numpy(dtype=float) / scale
        if all(np.linalg.norm(point - p) >= min_separation for p in points):
            chosen.append(idx)
            points.append(point)
        if len(chosen) == n:
            break
    return candidates.loc[chosen]


def slider_domain(
    candidates: pd.DataFrame, profiles: pd.DataFrame, lo: float = 0.5, hi: float = 99.5
) -> pd.Series:
    """Is the candidate's velocity and movement still recognisably a slider?

    Each of velocity, horizontal, and vertical movement must fall inside the
    range existing sliders cover. Without this the search drifts to slow,
    heavy-topspin pitches, which are curveballs, not new sliders. What can
    still be unusual is the *combination*.
    """
    ok = pd.Series(True, index=candidates.index)
    for col in PROFILE_SPACE:
        low, high = np.percentile(profiles[col], [lo, hi])
        ok &= candidates[col].between(low, high)
    return ok


def explore(
    pitches: pd.DataFrame,
    fitted: pd.DataFrame,
    params: ph.FlightParams,
    min_pitches: int = 200,
) -> dict:
    """Run the whole search; returns profiles, candidates, and the shortlist."""
    profiles = pitcher_profiles(pitches, fitted)
    profiles = profiles[profiles["n"] >= min_pitches].reset_index(drop=True)
    cands = simulate_candidates(candidate_grid(profiles), profiles, params)
    cands["plausible"] = plausibility(cands, profiles)
    cands["in_slider_domain"] = slider_domain(cands, profiles)
    cands["novelty"], threshold = novelty(cands, profiles)
    cands["distinct"] = cands["novelty"] > threshold
    keep = cands[cands["plausible"] & cands["in_slider_domain"] & cands["distinct"]]
    return {
        "profiles": profiles,
        "candidates": cands,
        "novelty_threshold": threshold,
        "shortlist": select_distinct(keep, profiles),
    }
