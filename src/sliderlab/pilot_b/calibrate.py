"""Pilot B: calibrate the flight model to Statcast and validate it.

What is observed and what is latent
-----------------------------------
Statcast publishes total spin rate and a two-dimensional spin axis, but not
how much of the spin is gyro spin, and it does not measure seam effects.
So two quantities are treated as latent and estimated per pitcher-season
from that pitcher's *training* pitches:

``efficiency``
    fraction of spin that is transverse (drives Magnus movement);
``axis_offset``
    rotation between the direction implied by the measured spin axis and
    the direction the ball actually moved (seam-shifted wake and axis
    measurement bias both land here).

Validation then asks a narrow, honest question: given those two numbers and
a held-out pitch's release velocity, spin rate, and spin axis, how well does
physics predict that pitch's movement, compared with baselines that have the
same or more per-pitcher freedom?

"Observed" movement is itself derived from Statcast's constant-acceleration
trajectory fit. It is the best public measurement, not independent physical
ground truth, and the constant-acceleration baseline is judged on the same
footing as the physics model.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from sliderlab import config
from sliderlab.pilot_b import physics as ph

#: Hawk-Eye replaced TrackMan in 2020. Before that Statcast's spin axis was
#: inferred *from* movement, which would make this validation circular.
#: 2020 was the shortened transition year, so calibration starts in 2021.
FIRST_MEASURED_AXIS_SEASON = 2021
MIN_PITCHES = 100
TRAIN_FRACTION = 0.7
EFFICIENCY_GRID = np.round(np.arange(0.0, 1.0001, 0.025), 3)

REQUIRED = [
    "vx0",
    "vy0",
    "vz0",
    "ax",
    "ay",
    "az",
    "release_speed",
    "release_spin_rate",
    "spin_axis",
    "home_team",
]
GROUP = ["pitcher", "season"]


# --------------------------------------------------------------------------
# Data preparation
# --------------------------------------------------------------------------
def prepare_pitches(sliders: pd.DataFrame) -> pd.DataFrame:
    """Sliders with measured spin axis, observed movement, and a time split."""
    df = sliders[sliders["season"] >= FIRST_MEASURED_AXIS_SEASON]
    df = df.dropna(subset=REQUIRED).copy()
    counts = df.groupby(GROUP)["vx0"].transform("size")
    df = df[counts >= MIN_PITCHES].copy()

    move = ph.movement_from_9p(
        df[["vx0", "vy0", "vz0"]].to_numpy(), df[["ax", "ay", "az"]].to_numpy()
    )
    df["obs_x"], df["obs_z"] = move[:, 0], move[:, 1]
    df["elevation"] = df["home_team"].map(ph.PARK_ELEVATION_FT).fillna(0.0)

    # Earliest 70% of each pitcher-season's sliders are "train".
    df = df.sort_values([*GROUP, "game_date", *config.PITCH_KEYS])
    rank = df.groupby(GROUP).cumcount()
    size = df.groupby(GROUP)["vx0"].transform("size")
    df["is_train"] = rank < np.floor(TRAIN_FRACTION * size)
    df["group_id"] = df.groupby(GROUP).ngroup()
    df["is_holdout_season"] = df["season"] == config.HOLDOUT_SEASON
    return df.reset_index(drop=True)


def simulate_frame(
    df: pd.DataFrame,
    efficiency,
    axis_offset=0.0,
    params: ph.FlightParams = ph.FlightParams(),
    n_steps: int = 24,
    return_fit: bool = False,
):
    """Run the flight model for every row of ``df``."""
    return ph.predict_movement(
        df[["vx0", "vy0", "vz0"]].to_numpy(),
        df["release_spin_rate"].to_numpy(),
        df["spin_axis"].to_numpy(),
        efficiency,
        axis_offset,
        params=params,
        elevation_ft=df["elevation"].to_numpy(),
        n_steps=n_steps,
        return_fit=return_fit,
        gyro_sign=np.where(df["p_throws"] == "L", -1.0, 1.0),
    )


# --------------------------------------------------------------------------
# Global drag coefficient
# --------------------------------------------------------------------------
def fit_drag_coefficient(
    df: pd.DataFrame, sample: int = 40_000, seed: int = config.RANDOM_SEED
) -> float:
    """Choose ``Cd`` so the simulated mean deceleration matches Statcast."""
    sub = df.sample(min(sample, len(df)), random_state=seed)

    def loss(cd: float) -> float:
        _, _, a_fit = simulate_frame(
            sub, 0.4, params=ph.FlightParams(cd=cd), n_steps=12, return_fit=True
        )
        return float(np.mean((a_fit[:, 1] - sub["ay"].to_numpy()) ** 2))

    return float(minimize_scalar(loss, bounds=(0.2, 0.5), method="bounded").x)


# --------------------------------------------------------------------------
# Per-pitcher-season latent parameters
# --------------------------------------------------------------------------
def fit_pitcher_parameters(
    train: pd.DataFrame,
    params: ph.FlightParams,
    grid: np.ndarray = EFFICIENCY_GRID,
    n_steps: int = 12,
) -> pd.DataFrame:
    """Estimate efficiency (and axis offset) for each pitcher-season.

    For every efficiency on the grid all training pitches are simulated.
    Rotating the Magnus direction rotates the transverse-spin part of the
    predicted movement, so for each efficiency the best axis offset has a
    closed form (a 2-D Procrustes rotation) and no second grid is needed.
    """
    gid = train["group_id"].to_numpy()
    n_groups = int(gid.max()) + 1
    ox, oz = train["obs_x"].to_numpy(), train["obs_z"].to_numpy()

    def gsum(values):
        return np.bincount(gid, weights=values, minlength=n_groups)

    best = {
        name: {
            "sse": np.full(n_groups, np.inf),
            "eff": np.zeros(n_groups),
            "offset": np.zeros(n_groups),
        }
        for name in ("m1", "m2")
    }
    spin = train["release_spin_rate"].to_numpy()
    for eff in grid:
        m = simulate_frame(train, eff, params=params, n_steps=n_steps)
        # Movement caused by the gyro component alone. It does not rotate
        # with the axis offset, so it is set aside before solving for it.
        gyro_only = simulate_frame(
            train.assign(release_spin_rate=spin * np.sqrt(1.0 - eff**2)),
            0.0,
            params=params,
            n_steps=n_steps,
        )
        sse_m1 = gsum((m[:, 0] - ox) ** 2 + (m[:, 1] - oz) ** 2)
        tx, tz = m[:, 0] - gyro_only[:, 0], m[:, 1] - gyro_only[:, 1]
        rx, rz = ox - gyro_only[:, 0], oz - gyro_only[:, 1]
        dot = gsum(tx * rx + tz * rz)
        cross = gsum(tx * rz - tz * rx)
        sse_m2 = gsum(tx**2 + tz**2) + gsum(rx**2 + rz**2) - 2 * np.hypot(dot, cross)
        candidates = {
            "m1": (sse_m1, np.zeros(n_groups)),
            "m2": (sse_m2, np.rad2deg(np.arctan2(cross, dot))),
        }
        for name, (sse, offset) in candidates.items():
            better = sse < best[name]["sse"]
            best[name]["sse"][better] = sse[better]
            best[name]["eff"][better] = eff
            best[name]["offset"][better] = offset[better]

    # The closed form treats the gyro and transverse contributions as
    # separable, which is only approximately true. Two corrective passes
    # with the full simulation remove the leftover rotation.
    eff_m2, offset_m2 = best["m2"]["eff"], best["m2"]["offset"]
    for _ in range(2):
        m = simulate_frame(
            train, eff_m2[gid], offset_m2[gid], params=params, n_steps=n_steps
        )
        gyro_only = simulate_frame(
            train.assign(release_spin_rate=spin * np.sqrt(1.0 - eff_m2[gid] ** 2)),
            0.0,
            params=params,
            n_steps=n_steps,
        )
        tx, tz = m[:, 0] - gyro_only[:, 0], m[:, 1] - gyro_only[:, 1]
        rx, rz = ox - gyro_only[:, 0], oz - gyro_only[:, 1]
        offset_m2 = offset_m2 + np.rad2deg(
            np.arctan2(gsum(tx * rz - tz * rx), gsum(tx * rx + tz * rz))
        )
    best["m2"]["offset"] = (offset_m2 + 180.0) % 360.0 - 180.0

    keys = train.groupby("group_id")[GROUP].first()
    out = keys.reindex(range(n_groups)).reset_index()
    out["n_train"] = np.bincount(gid, minlength=n_groups)
    out["eff_m1"] = best["m1"]["eff"]
    out["eff_m2"] = best["m2"]["eff"]
    out["offset_m2"] = best["m2"]["offset"]
    return out


# --------------------------------------------------------------------------
# Baselines
# --------------------------------------------------------------------------
_LINEAR_FEATURES = ["release_speed", "release_spin_rate", "axis_sin", "axis_cos"]


def _with_axis_components(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    rad = np.deg2rad(out["spin_axis"])
    out["axis_sin"], out["axis_cos"] = np.sin(rad), np.cos(rad)
    return out


def fit_linear_adjustment(train: pd.DataFrame) -> np.ndarray:
    """League-wide slopes of movement on within-pitcher feature deviations."""
    t = _with_axis_components(train)
    cols = [*_LINEAR_FEATURES, "obs_x", "obs_z"]
    dev = t[cols] - t.groupby("group_id")[cols].transform("mean")
    coef, *_ = np.linalg.lstsq(
        dev[_LINEAR_FEATURES].to_numpy(),
        dev[["obs_x", "obs_z"]].to_numpy(),
        rcond=None,
    )
    return coef  # (4, 2)


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------
def predict_all(
    df: pd.DataFrame,
    fitted: pd.DataFrame,
    params: ph.FlightParams,
    linear_coef: np.ndarray,
) -> pd.DataFrame:
    """Attach every model's movement prediction to each pitch."""
    out = _with_axis_components(df).merge(
        fitted[["pitcher", "season", "eff_m1", "eff_m2", "offset_m2"]],
        on=GROUP,
        how="left",
    )
    train = out[out["is_train"]]
    cols = [*_LINEAR_FEATURES, "obs_x", "obs_z"]
    means = train.groupby("group_id")[cols].mean().add_prefix("mean_")
    out = out.join(means, on="group_id")

    out["pred_mean_x"], out["pred_mean_z"] = out["mean_obs_x"], out["mean_obs_z"]

    dev = np.column_stack([out[c] - out[f"mean_{c}"] for c in _LINEAR_FEATURES])
    adj = dev @ linear_coef
    out["pred_linear_x"] = out["mean_obs_x"] + adj[:, 0]
    out["pred_linear_z"] = out["mean_obs_z"] + adj[:, 1]

    m1 = simulate_frame(out, out["eff_m1"].to_numpy(), params=params)
    out["pred_physics_m1_x"], out["pred_physics_m1_z"] = m1[:, 0], m1[:, 1]
    m2, _, a_fit = simulate_frame(
        out,
        out["eff_m2"].to_numpy(),
        out["offset_m2"].to_numpy(),
        params=params,
        return_fit=True,
    )
    out["pred_physics_m2_x"], out["pred_physics_m2_z"] = m2[:, 0], m2[:, 1]
    out["pred_ay"] = a_fit[:, 1]

    # Same model, but each pitch uses the pitcher's mean training axis, so
    # only velocity and spin-rate variation move the prediction. This
    # isolates how much per-pitch axis measurement noise costs.
    mean_axis = np.rad2deg(np.arctan2(out["mean_axis_sin"], out["mean_axis_cos"]))
    m3 = simulate_frame(
        out.assign(spin_axis=mean_axis % 360.0),
        out["eff_m2"].to_numpy(),
        out["offset_m2"].to_numpy(),
        params=params,
    )
    # The offset was fitted against per-pitch axes; remove the small mean
    # shift that swapping in the mean axis introduces, using training rows.
    out["pred_physics_m3_x"], out["pred_physics_m3_z"] = m3[:, 0], m3[:, 1]
    tr = out[out["is_train"]]
    shift = pd.DataFrame(
        {
            "sx": (tr["obs_x"] - tr["pred_physics_m3_x"])
            .groupby(tr["group_id"])
            .mean(),
            "sz": (tr["obs_z"] - tr["pred_physics_m3_z"])
            .groupby(tr["group_id"])
            .mean(),
        }
    )
    out = out.join(shift, on="group_id")
    out["pred_physics_m3_x"] += out.pop("sx")
    out["pred_physics_m3_z"] += out.pop("sz")
    return out


MODELS = {
    "pitcher mean (constant acceleration)": "mean",
    "pitcher mean + linear adjustment": "linear",
    "physics: efficiency only": "physics_m1",
    "physics: efficiency + axis offset": "physics_m2",
    "physics: mean axis, velocity/spin vary": "physics_m3",
}


def score(predictions: pd.DataFrame) -> pd.DataFrame:
    """Held-out movement error (inches) by model and season block."""
    test = predictions[~predictions["is_train"]]
    blocks = {
        "development 2021-2024": test[~test["is_holdout_season"]],
        f"holdout {config.HOLDOUT_SEASON}": test[test["is_holdout_season"]],
    }
    rows = []
    for block, grp in blocks.items():
        if grp.empty:
            continue
        for label, key in MODELS.items():
            ex = grp[f"pred_{key}_x"] - grp["obs_x"]
            ez = grp[f"pred_{key}_z"] - grp["obs_z"]
            rows.append(
                {
                    "block": block,
                    "model": label,
                    "n_pitches": len(grp),
                    "mae_horizontal": ex.abs().mean(),
                    "mae_vertical": ez.abs().mean(),
                    "rmse_horizontal": np.sqrt((ex**2).mean()),
                    "rmse_vertical": np.sqrt((ez**2).mean()),
                    "mean_2d_error": np.hypot(ex, ez).mean(),
                    "bias_horizontal": ex.mean(),
                    "bias_vertical": ez.mean(),
                }
            )
    return pd.DataFrame(rows)


def fit_full_seasons(
    df: pd.DataFrame, params: ph.FlightParams
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit latent parameters using every pitch of each pitcher-season."""
    full = df.copy()
    full["group_id"] = full.groupby(GROUP).ngroup()
    return full, fit_pitcher_parameters(full, params)


def season_transfer(
    full: pd.DataFrame, fitted: pd.DataFrame, params: ph.FlightParams
) -> pd.DataFrame:
    """Does a pitcher's fitted physics carry over to his next season?

    ``full`` and ``fitted`` come from :func:`fit_full_seasons`, so the
    latent parameters use all of season ``t``. They are then
    combined with the *release conditions* of season ``t + 1`` (velocity,
    spin rate, spin axis) to predict that season's mean movement. The
    baseline simply carries last season's mean movement forward. This is
    the test that matters for pitch design: it asks whether physics tracks
    what happens when a pitcher changes his slider.
    """
    means = (
        full.groupby(GROUP)
        .agg(
            obs_x=("obs_x", "mean"),
            obs_z=("obs_z", "mean"),
            n=("obs_x", "size"),
            p_throws=("p_throws", "first"),
        )
        .reset_index()
    )
    prev = fitted[["pitcher", "season", "eff_m2", "offset_m2"]].merge(
        means[["pitcher", "season", "obs_x", "obs_z"]], on=GROUP
    )
    prev = prev.rename(
        columns={
            "eff_m2": "eff_prev",
            "offset_m2": "offset_prev",
            "obs_x": "prev_x",
            "obs_z": "prev_z",
        }
    )
    prev["season"] += 1

    nxt = full.merge(prev, on=GROUP, how="inner")
    pred = simulate_frame(
        nxt, nxt["eff_prev"].to_numpy(), nxt["offset_prev"].to_numpy(), params=params
    )
    nxt["phys_x"], nxt["phys_z"] = pred[:, 0], pred[:, 1]
    out = (
        nxt.groupby(GROUP)
        .agg(
            obs_x=("obs_x", "mean"),
            obs_z=("obs_z", "mean"),
            phys_x=("phys_x", "mean"),
            phys_z=("phys_z", "mean"),
            prev_x=("prev_x", "first"),
            prev_z=("prev_z", "first"),
            n=("obs_x", "size"),
        )
        .reset_index()
    )
    out["err_physics"] = np.hypot(
        out["phys_x"] - out["obs_x"], out["phys_z"] - out["obs_z"]
    )
    out["err_carry_forward"] = np.hypot(
        out["prev_x"] - out["obs_x"], out["prev_z"] - out["obs_z"]
    )
    out["shape_change"] = out["err_carry_forward"]  # how far the slider moved
    return out


def infer_efficiency(pitches: pd.DataFrame, params: ph.FlightParams) -> pd.DataFrame:
    """Per-pitcher-season efficiency for an arbitrary set of pitches.

    Used as a sanity check on the lift model: four-seam fastballs are known
    to be close to fully efficient, so they should come out near 1.
    """
    df = pitches.dropna(subset=REQUIRED).copy()
    df["season"] = df["game_date"].dt.year
    counts = df.groupby(GROUP)["vx0"].transform("size")
    df = df[counts >= MIN_PITCHES].copy()
    move = ph.movement_from_9p(
        df[["vx0", "vy0", "vz0"]].to_numpy(), df[["ax", "ay", "az"]].to_numpy()
    )
    df["obs_x"], df["obs_z"] = move[:, 0], move[:, 1]
    df["elevation"] = df["home_team"].map(ph.PARK_ELEVATION_FT).fillna(0.0)
    df["group_id"] = df.groupby(GROUP).ngroup()
    return fit_pitcher_parameters(df, params)


def run_calibration(sliders: pd.DataFrame) -> dict:
    """Full Pilot B calibration: returns params, fits, predictions, scores."""
    df = prepare_pitches(sliders)
    dev_train = df[df["is_train"] & ~df["is_holdout_season"]]
    cd = fit_drag_coefficient(dev_train)
    params = ph.FlightParams(cd=cd)
    fitted = fit_pitcher_parameters(df[df["is_train"]], params)
    linear_coef = fit_linear_adjustment(dev_train)
    predictions = predict_all(df, fitted, params, linear_coef)
    return {
        "pitches": df,
        "params": params,
        "fitted": fitted,
        "linear_coef": linear_coef,
        "predictions": predictions,
        "scores": score(predictions),
    }
