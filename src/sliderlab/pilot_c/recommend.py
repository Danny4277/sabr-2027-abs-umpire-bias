"""Pilot C: individualized slider recommendations and their evaluation.

For one pitcher-season the pipeline is:

1. take the pitcher's own release conditions and fitted flight parameters
   (from Pilot B);
2. vary velocity, spin rate, spin axis, and spin efficiency inside limits
   centred on what *this pitcher* already does (the individual constraint);
3. turn every variation into movement with the flight model;
4. score each resulting shape with the outcome model, in the context of the
   pitcher's own release point and fastball; and
5. recommend the best-scoring reachable shape.

Three benchmarks are scored the same way: the pitcher's current slider, the
league-average slider, and a "generic" recommendation, the single shape the
outcome model likes best league-wide with no individual constraint.

Model scores cannot show that a recommended pitch would work. The
retrospective test at the bottom uses what pitchers actually did next
season as the nearest available evidence.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import chi2

from sliderlab import config
from sliderlab.pilot_b import physics as ph
from sliderlab.pilot_c import outcome as oc

SHAPE = oc.SHAPE  # release_speed, hb_glove, ivb (Statcast units, inches)
KEYS = ["pitcher", "season"]


@dataclass(frozen=True)
class Constraints:
    """How far a pitcher may move from his current release conditions."""

    velo_delta: tuple[float, float] = (-2.0, 1.0)  # mph
    spin_scale: tuple[float, float] = (0.96, 1.04)  # fraction of current rpm
    axis_delta: tuple[float, float] = (-40.0, 40.0)  # degrees
    eff_delta: tuple[float, float] = (-0.15, 0.15)  # spin efficiency
    n_velo: int = 7
    n_spin: int = 3
    n_axis: int = 9
    n_eff: int = 7

    def grid(self) -> pd.DataFrame:
        axes = np.meshgrid(
            np.linspace(*self.velo_delta, self.n_velo),
            np.linspace(*self.spin_scale, self.n_spin),
            np.linspace(*self.axis_delta, self.n_axis),
            np.linspace(*self.eff_delta, self.n_eff),
            indexing="ij",
        )
        names = ["d_velo", "spin_scale", "d_axis", "d_eff"]
        return pd.DataFrame({n: a.ravel() for n, a in zip(names, axes, strict=True)})


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
def unit_slopes(pitches: pd.DataFrame) -> tuple[float, float]:
    """Inches of Statcast movement per inch of flight-model movement.

    Statcast measures movement over a slightly longer flight than the model
    does, so the two differ by a nearly constant factor. Only *changes* in
    movement are converted, so no intercept is needed.
    """
    ok = pitches[["obs_x", "obs_z", "pfx_x", "pfx_z"]].dropna()
    sx = np.polyfit(ok["obs_x"], ok["pfx_x"] * 12.0, 1)[0]
    sz = np.polyfit(ok["obs_z"], ok["pfx_z"] * 12.0, 1)[0]
    return float(sx), float(sz)


def pitcher_inputs(
    profiles: pd.DataFrame, pitcher_seasons: pd.DataFrame, season: int
) -> pd.DataFrame:
    """Join flight-model profiles with Statcast pitcher-season features."""
    ps = pitcher_seasons[
        (pitcher_seasons["season"] == season) & pitcher_seasons["eligible"]
    ]
    cols = [
        *KEYS,
        "velo",
        "hb_glove",
        "ivb",
        "rel_side_arm",
        "rel_height",
        "extension",
        "fb_velo",
        "fb_hb_glove",
        "fb_ivb",
        "whiff_rate",
        "swstr_rate",
        "rv100",
        "n_sliders",
    ]
    phys = profiles[
        [
            *KEYS,
            "player_name",
            "p_throws",
            "spin_rate",
            "spin_axis",
            "efficiency",
            "axis_offset",
            "vx_ratio",
            "vz_ratio",
        ]
    ]
    out = ps[cols].merge(phys, on=KEYS, how="inner")
    out = out.dropna(subset=["fb_velo", "rel_height", "extension"])
    return out.rename(
        columns={
            "velo": "release_speed",
            "rel_height": "release_pos_z",
            "extension": "release_extension",
        }
    ).reset_index(drop=True)


# --------------------------------------------------------------------------
# Candidate generation (physics)
# --------------------------------------------------------------------------
def _simulate(p: pd.DataFrame, velo, spin, axis, eff, params) -> np.ndarray:
    v0 = ph.typical_release_velocity(
        velo, p["vx_ratio"].to_numpy(), p["vz_ratio"].to_numpy()
    )
    return ph.predict_movement(
        v0, spin, axis, eff, p["axis_offset"].to_numpy(), params=params, n_steps=12
    )


def pitcher_candidates(
    inputs: pd.DataFrame,
    params: ph.FlightParams,
    slopes: tuple[float, float],
    constraints: Constraints = Constraints(),
) -> pd.DataFrame:
    """Every reachable slider shape for every pitcher in ``inputs``."""
    grid = constraints.grid()
    n_p, n_c = len(inputs), len(grid)
    p = inputs.loc[inputs.index.repeat(n_c)].reset_index(drop=True)
    g = pd.concat([grid] * n_p, ignore_index=True)

    eff = np.clip(p["efficiency"].to_numpy() + g["d_eff"].to_numpy(), 0.02, 1.0)
    new = _simulate(
        p,
        p["release_speed"].to_numpy() + g["d_velo"].to_numpy(),
        p["spin_rate"].to_numpy() * g["spin_scale"].to_numpy(),
        p["spin_axis"].to_numpy() + g["d_axis"].to_numpy(),
        eff,
        params,
    )
    base = _simulate(
        p,
        p["release_speed"].to_numpy(),
        p["spin_rate"].to_numpy(),
        p["spin_axis"].to_numpy(),
        p["efficiency"].to_numpy(),
        params,
    )
    # Apply the modelled *change* to the pitcher's measured movement, so any
    # constant model bias for this pitcher cancels.
    out = p[KEYS].copy()
    out["cand_id"] = np.tile(np.arange(n_c), n_p)
    out[["d_velo", "spin_scale", "d_axis"]] = g[["d_velo", "spin_scale", "d_axis"]]
    out["d_eff"] = eff - p["efficiency"].to_numpy()
    out["release_speed"] = p["release_speed"] + g["d_velo"]
    out["hb_glove"] = p["hb_glove"] + slopes[0] * (new[:, 0] - base[:, 0])
    out["ivb"] = p["ivb"] + slopes[1] * (new[:, 1] - base[:, 1])
    return out


# --------------------------------------------------------------------------
# Scoring (outcome model)
# --------------------------------------------------------------------------
_CTX_COLS = oc.PITCHER_CONTEXT


def score_shapes(
    shapes: pd.DataFrame,
    inputs: pd.DataFrame,
    models: oc.OutcomeModels,
    weights: pd.DataFrame,
    chunk: int = 150_000,
) -> pd.DataFrame:
    """Context-averaged model scores for rows of (pitcher, season, shape).

    Each shape is evaluated for its pitcher's release point and fastball,
    across the league mix of counts and batter handedness.
    """
    ctx = inputs.set_index(KEYS)[_CTX_COLS]
    results = []
    for start in range(0, len(shapes), chunk):
        part = shapes.iloc[start : start + chunk]
        base = part[[*KEYS, *SHAPE]].join(ctx, on=KEYS).reset_index(drop=True)
        base["_row"] = np.arange(len(base))
        wide = base.merge(weights, how="cross")
        scored = models.score(oc.add_derived(wide))
        scored = scored.mul(wide["weight"].to_numpy(), axis=0)
        agg = scored.groupby(wide["_row"].to_numpy()).sum()
        agg.index = part.index
        results.append(agg)
    return pd.concat(results)


def league_shape_stats(pitcher_seasons: pd.DataFrame, through: int):
    """Mean and covariance of eligible slider shapes in seasons ``<= through``."""
    ps = pitcher_seasons[
        pitcher_seasons["eligible"] & (pitcher_seasons["season"] <= through)
    ]
    shape = ps[["velo", "hb_glove", "ivb"]].dropna().to_numpy()
    return shape.mean(axis=0), np.cov(shape, rowvar=False), shape


def generic_recommendation(
    inputs: pd.DataFrame,
    models: oc.OutcomeModels,
    weights: pd.DataFrame,
    pitcher_seasons: pd.DataFrame,
    season: int,
    n_pitchers: int = 120,
    n_grid: tuple[int, int, int] = (9, 13, 13),
) -> dict[str, float]:
    """The single shape the outcome model prefers on average, league-wide.

    Searched over shapes that exist somewhere in the league (inside the
    joint 95% region of observed shapes) but with no regard to whether a
    given pitcher could produce it.
    """
    mean, cov, shape = league_shape_stats(pitcher_seasons, season)
    lo, hi = np.percentile(shape, [1, 99], axis=0)
    axes = np.meshgrid(
        *[np.linspace(lo[i], hi[i], n_grid[i]) for i in range(3)], indexing="ij"
    )
    grid = np.column_stack([a.ravel() for a in axes])
    delta = grid - mean
    d2 = np.einsum("ij,jk,ik->i", delta, np.linalg.inv(cov), delta)
    grid = grid[d2 <= chi2.ppf(0.95, 3)]

    sample = inputs.sample(
        min(n_pitchers, len(inputs)), random_state=config.RANDOM_SEED
    )
    shapes = pd.DataFrame(np.tile(grid, (len(sample), 1)), columns=SHAPE)
    shapes["pitcher"] = np.repeat(sample["pitcher"].to_numpy(), len(grid))
    shapes["season"] = season
    shapes["gid"] = np.tile(np.arange(len(grid)), len(sample))
    scores = score_shapes(shapes, inputs, models, weights)
    best = scores["xrv100"].groupby(shapes["gid"]).mean().idxmax()
    return dict(zip(SHAPE, grid[best], strict=True))


# --------------------------------------------------------------------------
# Recommendation table
# --------------------------------------------------------------------------
def recommend(
    inputs: pd.DataFrame,
    models: oc.OutcomeModels,
    weights: pd.DataFrame,
    params: ph.FlightParams,
    slopes: tuple[float, float],
    pitcher_seasons: pd.DataFrame,
    season: int,
    constraints: Constraints = Constraints(),
) -> pd.DataFrame:
    """One row per pitcher: the individualized pick and three benchmarks."""
    cands = pitcher_candidates(inputs, params, slopes, constraints)
    cands = cands.join(score_shapes(cands, inputs, models, weights))

    mean, cov, _ = league_shape_stats(pitcher_seasons, season)
    sd = np.sqrt(np.diag(cov))
    generic = generic_recommendation(inputs, models, weights, pitcher_seasons, season)

    best = cands.loc[cands.groupby(KEYS)["xrv100"].idxmax()].set_index(KEYS)
    out = inputs.set_index(KEYS)[
        [
            "player_name",
            "p_throws",
            *SHAPE,
            "whiff_rate",
            "swstr_rate",
            "rv100",
            "n_sliders",
        ]
    ].copy()
    out = out.rename(columns={c: f"current_{c}" for c in SHAPE})
    for c in SHAPE:
        out[f"individual_{c}"] = best[c]
        out[f"league_{c}"] = mean[SHAPE.index(c)]
        out[f"generic_{c}"] = generic[c]
    for c in ("d_velo", "spin_scale", "d_axis", "d_eff"):
        out[f"individual_{c}"] = best[c]
    # Same search, ranked by predicted swinging-strike rate instead of run
    # value, to see whether the choice of objective changes the conclusion.
    best_sw = cands.loc[cands.groupby(KEYS)["xswstr"].idxmax()].set_index(KEYS)
    for c in SHAPE:
        out[f"individual_sw_{c}"] = best_sw[c]

    # Score all four shapes for every pitcher with the same function.
    for name in ("current", "individual", "individual_sw", "league", "generic"):
        shapes = out[[f"{name}_{c}" for c in SHAPE]].reset_index()
        shapes.columns = [*KEYS, *SHAPE]
        sc = score_shapes(shapes, inputs, models, weights)
        out[f"{name}_xrv100"] = sc["xrv100"].to_numpy()
        out[f"{name}_xswstr"] = sc["xswstr"].to_numpy()

    # Reachability: distance (in league SDs) from each benchmark shape to the
    # nearest shape this pitcher can produce under his constraints.
    cand_shape = cands[SHAPE].to_numpy().reshape(len(inputs), -1, 3) / sd
    order = cands[KEYS].drop_duplicates().set_index(KEYS).index
    for name in ("league", "generic"):
        target = out.loc[order, [f"{name}_{c}" for c in SHAPE]].to_numpy() / sd
        dist = np.linalg.norm(cand_shape - target[:, None, :], axis=2).min(axis=1)
        out.loc[order, f"{name}_reach_distance"] = dist
    return out.reset_index()


# --------------------------------------------------------------------------
# Retrospective evaluation
# --------------------------------------------------------------------------
BENCHMARKS = ("individual", "individual_sw", "league", "generic")
OUTCOMES = {"rv100": "n_sliders", "swstr_rate": "n_sliders", "whiff_rate": "n_swings"}


def retrospective_table(
    recs: pd.DataFrame, pitcher_seasons: pd.DataFrame, through: int
) -> pd.DataFrame:
    """Attach what each pitcher actually did, and got, the following season.

    ``progress_<benchmark>`` is how much closer (in league SDs of velocity
    and movement) the pitcher's next-season slider was to that benchmark's
    target than his current slider was. Positive means he moved toward it.
    """
    _, cov, _ = league_shape_stats(pitcher_seasons, through)
    sd = np.sqrt(np.diag(cov))
    nxt = pitcher_seasons[pitcher_seasons["eligible"]][
        ["pitcher", "season", "velo", "hb_glove", "ivb", *OUTCOMES]
    ].copy()
    nxt["season"] -= 1
    nxt = nxt.rename(
        columns={
            "velo": "next_release_speed",
            "hb_glove": "next_hb_glove",
            "ivb": "next_ivb",
            **{o: f"next_{o}" for o in OUTCOMES},
        }
    )
    tab = recs.merge(nxt, on=KEYS, how="inner")

    cur = tab[[f"current_{c}" for c in SHAPE]].to_numpy() / sd
    new = tab[[f"next_{c}" for c in SHAPE]].to_numpy() / sd
    tab["actual_change"] = np.linalg.norm(new - cur, axis=1)
    for b in BENCHMARKS:
        target = tab[[f"{b}_{c}" for c in SHAPE]].to_numpy() / sd
        gap = np.linalg.norm(target - cur, axis=1)
        tab[f"gap_{b}"] = gap
        tab[f"progress_{b}"] = gap - np.linalg.norm(target - new, axis=1)
    for o in ("rv100", "swstr_rate", "whiff_rate"):
        tab[f"d_{o}"] = tab[f"next_{o}"] - tab[o]
    return tab


def add_model_gain(
    tab: pd.DataFrame,
    inputs: pd.DataFrame,
    models: oc.OutcomeModels,
    weights: pd.DataFrame,
) -> pd.DataFrame:
    """Model-predicted value of the change each pitcher *actually* made.

    The next-season shape is scored with the earlier season's model and the
    earlier season's pitcher context, so nothing from the outcome season
    leaks into the prediction except the shape itself.
    """
    shapes = tab[[*KEYS, *[f"next_{c}" for c in SHAPE]]].copy()
    shapes.columns = [*KEYS, *SHAPE]
    sc = score_shapes(shapes, inputs, models, weights)
    out = tab.copy()
    out["model_gain_xrv100"] = sc["xrv100"].to_numpy() - out["current_xrv100"]
    out["model_gain_xswstr"] = sc["xswstr"].to_numpy() - out["current_xswstr"]
    return out


def partial_effect(
    tab: pd.DataFrame,
    predictor: str,
    outcome: str,
    n_boot: int = 2000,
    seed: int = config.RANDOM_SEED,
) -> dict[str, float]:
    """Slope of next-season outcome change on ``predictor``.

    The current outcome level is included as a covariate because extreme
    seasons regress toward the mean regardless of what the pitcher changes.
    Both variables are standardised, so the slope reads like a correlation.
    The interval is a pitcher-level bootstrap.
    """
    df = tab[[predictor, f"d_{outcome}", outcome, "pitcher"]].dropna()
    result = {"predictor": predictor, "outcome": outcome, "n": len(df)}
    if len(df) < 10:
        return {**result, "slope": np.nan, "ci_low": np.nan, "ci_high": np.nan}

    def z(values: np.ndarray) -> np.ndarray:
        return (values - values.mean()) / values.std()

    x_all = df[predictor].to_numpy(float)
    y_all = df[f"d_{outcome}"].to_numpy(float)
    c_all = df[outcome].to_numpy(float)

    def slope(rows: np.ndarray) -> float:
        design = np.column_stack([np.ones(len(rows)), z(x_all[rows]), z(c_all[rows])])
        return float(np.linalg.lstsq(design, z(y_all[rows]), rcond=None)[0][1])

    rng = np.random.default_rng(seed)
    clusters = list(df.groupby("pitcher").indices.values())
    boots = [
        slope(
            np.concatenate(
                [clusters[i] for i in rng.integers(0, len(clusters), len(clusters))]
            )
        )
        for _ in range(n_boot)
    ]
    return {
        **result,
        "slope": slope(np.arange(len(df))),
        "ci_low": float(np.quantile(boots, 0.025)),
        "ci_high": float(np.quantile(boots, 0.975)),
    }
