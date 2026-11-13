"""Pilot A: forecast next-season slider performance.

Every row pairs a pitcher-season ``t`` (features) with the same pitcher's
season ``t + 1`` (target). All features are computed from seasons ``<= t``
and every model evaluated on target season ``T`` is fitted only on pairs
whose target season is ``< T``, so no future information reaches a forecast.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, LGBMRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegressionCV, RidgeCV
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from sliderlab import config

# --------------------------------------------------------------------------
# Targets
# --------------------------------------------------------------------------
#: target column -> the count column that acts as its denominator.
TARGETS = {
    "whiff_rate": "n_swings",
    "csw_rate": "n_sliders",
    "rv100": "n_sliders",
}

# --------------------------------------------------------------------------
# Feature groups (the ablation in the notebook adds them one at a time)
# --------------------------------------------------------------------------
OUTCOME_FEATURES = [
    "whiff_rate",
    "csw_rate",
    "chase_rate",
    "zone_rate",
    "rv100",
    "xwobacon",
    "n_sliders",
    "n_swings",
    "marcel",
    "career_mean",
    "age",
]
SHAPE_FEATURES = [
    "velo",
    "spin_rate",
    "hb_glove",
    "ivb",
    "axis_sin",
    "axis_cos",
    "usage",
    "hb_sd",
    "ivb_sd",
    "velo_sd",
    "rel_side_arm",
    "rel_height",
    "extension",
    "fb_velo",
    "velo_diff",
    "hb_diff",
    "ivb_diff",
    "sweeper_share",
]
#: columns whose year-over-year change (t minus t-1) is used as a feature.
CHANGE_BASE = [
    "velo",
    "spin_rate",
    "hb_glove",
    "ivb",
    "usage",
    "velo_diff",
    "hb_diff",
    "ivb_diff",
    "rel_side_arm",
    "rel_height",
    "extension",
    "fb_velo",
    "sweeper_share",
]
CHANGE_FEATURES = [f"d_{c}" for c in CHANGE_BASE] + ["has_prev"]

FEATURE_SETS = {
    "outcomes": OUTCOME_FEATURES,
    "outcomes+shape": OUTCOME_FEATURES + SHAPE_FEATURES,
    "outcomes+shape+changes": OUTCOME_FEATURES + SHAPE_FEATURES + CHANGE_FEATURES,
}

MARCEL_WEIGHTS = (5.0, 4.0, 3.0)  # seasons t, t-1, t-2
#: Candidate amounts of regression to the mean (in swings or pitches).
MARCEL_REGRESSION_GRID = (
    25,
    50,
    100,
    150,
    250,
    400,
    700,
    1000,
    1500,
    2500,
    4000,
    8000,
    16000,
)
#: Minimum sliders for a prior season to count as history / a change baseline.
MIN_HISTORY_SLIDERS = 50


# --------------------------------------------------------------------------
# Table construction
# --------------------------------------------------------------------------
def _lag(ps: pd.DataFrame, cols: list[str], k: int) -> pd.DataFrame:
    """Values of ``cols`` from the same pitcher ``k`` seasons earlier."""
    shifted = ps[["pitcher", "season", *cols]].copy()
    shifted["season"] += k
    return ps[["pitcher", "season"]].merge(
        shifted, on=["pitcher", "season"], how="left"
    )[cols]


def marcel_projection(ps: pd.DataFrame, target: str, regression_n: float) -> pd.Series:
    """Weighted three-year average regressed toward that season's league mean.

    ``regression_n`` is the number of league-average denominator units
    (swings or pitches) added to the pitcher's record.
    """
    denom = TARGETS[target]
    usable = ps[ps["n_sliders"] >= MIN_HISTORY_SLIDERS]
    league = (
        usable.assign(num=usable[target] * usable[denom])
        .groupby("season")[["num", denom]]
        .sum()
    )
    league_mean = ps["season"].map(league["num"] / league[denom])

    num = pd.Series(0.0, index=ps.index)
    den = pd.Series(0.0, index=ps.index)
    for k, w in enumerate(MARCEL_WEIGHTS):
        lag = _lag(ps, list(dict.fromkeys([target, denom, "n_sliders"])), k)
        ok = (lag["n_sliders"] >= MIN_HISTORY_SLIDERS) & lag[target].notna()
        n = lag[denom].where(ok, 0.0).to_numpy()
        num += w * n * lag[target].where(ok, 0.0).to_numpy()
        den += w * n
    return (num + regression_n * league_mean) / (den + regression_n)


def career_mean(ps: pd.DataFrame, target: str) -> pd.Series:
    """Denominator-weighted mean of every season up to and including ``t``."""
    denom = TARGETS[target]
    ordered = ps.sort_values(["pitcher", "season"])
    ok = ordered[target].notna()
    num = (
        (ordered[target].where(ok, 0.0) * ordered[denom].where(ok, 0.0))
        .groupby(ordered["pitcher"])
        .cumsum()
    )
    den = ordered[denom].where(ok, 0.0).groupby(ordered["pitcher"]).cumsum()
    return (num / den.replace(0, np.nan)).reindex(ps.index)


def build_forecast_table(
    pitcher_seasons: pd.DataFrame, target: str = "whiff_rate", regression_n=150.0
) -> pd.DataFrame:
    """One row per eligible (season t, season t+1) pair for ``target``."""
    if target not in TARGETS:
        raise ValueError(f"unknown target {target!r}")
    ps = pitcher_seasons.sort_values(["pitcher", "season"]).reset_index(drop=True)

    ps["axis_sin"] = np.sin(np.deg2rad(ps["spin_axis"]))
    ps["axis_cos"] = np.cos(np.deg2rad(ps["spin_axis"]))
    ps["marcel"] = marcel_projection(ps, target, regression_n)
    ps["career_mean"] = career_mean(ps, target)

    prev = _lag(ps, [*CHANGE_BASE, "n_sliders"], 1)
    has_prev = prev["n_sliders"] >= MIN_HISTORY_SLIDERS
    for col in CHANGE_BASE:
        ps[f"d_{col}"] = (ps[col] - prev[col].to_numpy()).where(has_prev.to_numpy())
    ps["has_prev"] = has_prev.to_numpy().astype(float)

    nxt = _lag(ps, [target, TARGETS[target], "eligible"], -1)
    ps["y_next"] = nxt[target].to_numpy()
    ps["denom_next"] = nxt[TARGETS[target]].to_numpy()
    next_ok = (nxt["eligible"] == True).to_numpy()  # noqa: E712 (NaN -> False)

    table = ps[ps["eligible"] & next_ok & ps["y_next"].notna()].copy()
    table["target_season"] = table["season"] + 1
    table["y_now"] = table[target]
    table["improved"] = (table["y_next"] > table["y_now"]).astype(int)
    return table.reset_index(drop=True)


# --------------------------------------------------------------------------
# Models
# --------------------------------------------------------------------------
def make_ridge() -> object:
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        RidgeCV(alphas=np.logspace(-1, 3, 25)),
    )


def make_gbm() -> LGBMRegressor:
    """Deliberately small, fixed hyper-parameters: ~1k training rows."""
    return LGBMRegressor(
        n_estimators=300,
        learning_rate=0.03,
        num_leaves=6,
        max_depth=3,
        min_child_samples=25,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.7,
        reg_lambda=10.0,
        objective="l1",
        random_state=config.RANDOM_SEED,
        verbose=-1,
    )


def make_logistic() -> object:
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegressionCV(
            Cs=10,
            max_iter=2000,
            l1_ratios=(0.0,),
            scoring="neg_log_loss",
            use_legacy_attributes=False,
        ),
    )


def make_gbm_classifier() -> LGBMClassifier:
    return LGBMClassifier(
        n_estimators=200,
        learning_rate=0.03,
        num_leaves=6,
        max_depth=3,
        min_child_samples=25,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.7,
        reg_lambda=10.0,
        random_state=config.RANDOM_SEED,
        verbose=-1,
    )


# --------------------------------------------------------------------------
# Chronological backtest
# --------------------------------------------------------------------------
@dataclass
class BacktestResult:
    predictions: pd.DataFrame  # one row per test pair, one column per model
    scores: pd.DataFrame  # MAE / RMSE / R2 by target season and model


def sampling_noise_mae(table: pd.DataFrame, target: str) -> pd.Series:
    """Expected |error| from binomial sampling alone in the *target* season.

    Even a perfect forecast of true talent cannot beat this. Only defined
    for rate targets; returns NaN otherwise.
    """
    if target == "rv100":
        return pd.Series(np.nan, index=table.index)
    p = table["y_next"].clip(0.01, 0.99)
    return np.sqrt(2 / np.pi) * np.sqrt(p * (1 - p) / table["denom_next"])


def tune_marcel_regression(train_ps: pd.DataFrame, target: str, grid=None) -> float:
    """Pick the Marcel regression amount using training pairs only."""
    grid = grid or MARCEL_REGRESSION_GRID
    best, best_mae = grid[0], np.inf
    for n in grid:
        tab = build_forecast_table(train_ps, target, regression_n=n)
        mae = (tab["marcel"] - tab["y_next"]).abs().mean()
        if mae < best_mae:
            best, best_mae = n, mae
    return float(best)


def backtest(
    pitcher_seasons: pd.DataFrame,
    target: str = "whiff_rate",
    test_seasons=(2021, 2022, 2023, 2024, 2025),
) -> BacktestResult:
    """Expanding-window backtest over ``test_seasons`` (target seasons)."""
    preds = []
    for season in test_seasons:
        # Everything that existed before the test target season was played.
        history = pitcher_seasons[pitcher_seasons["season"] < season]
        reg_n = tune_marcel_regression(history, target)
        train = build_forecast_table(history, target, reg_n)

        visible = pitcher_seasons[pitcher_seasons["season"] <= season]
        full = build_forecast_table(visible, target, reg_n)
        test = full[full["target_season"] == season].copy()
        if train.empty or test.empty:
            continue

        out = test[
            [
                "pitcher",
                "player_name",
                "season",
                "target_season",
                "y_now",
                "y_next",
                "denom_next",
                "improved",
            ]
        ].copy()
        out["persistence"] = test["y_now"]
        out["career_mean"] = test["career_mean"]
        out["marcel"] = test["marcel"]
        out["league_mean"] = train["y_next"].mean()

        for name, cols in FEATURE_SETS.items():
            model = make_ridge().fit(train[cols], train["y_next"])
            out[f"ridge[{name}]"] = model.predict(test[cols])
        full_cols = FEATURE_SETS["outcomes+shape+changes"]
        out["gbm[outcomes]"] = (
            make_gbm()
            .fit(train[OUTCOME_FEATURES], train["y_next"])
            .predict(test[OUTCOME_FEATURES])
        )
        out["gbm[outcomes+shape+changes]"] = (
            make_gbm().fit(train[full_cols], train["y_next"]).predict(test[full_cols])
        )

        # Probability that the pitcher improves on this season's value.
        out["p_improve[base_rate]"] = train["improved"].mean()
        out["p_improve[logistic_outcomes]"] = (
            make_logistic()
            .fit(train[OUTCOME_FEATURES], train["improved"])
            .predict_proba(test[OUTCOME_FEATURES])[:, 1]
        )
        out["p_improve[logistic_full]"] = (
            make_logistic()
            .fit(train[full_cols], train["improved"])
            .predict_proba(test[full_cols])[:, 1]
        )
        out["p_improve[gbm_full]"] = (
            make_gbm_classifier()
            .fit(train[full_cols], train["improved"])
            .predict_proba(test[full_cols])[:, 1]
        )
        out["noise_mae"] = sampling_noise_mae(test, target).to_numpy()
        out["n_train"] = len(train)
        out["marcel_regression_n"] = reg_n
        preds.append(out)

    predictions = pd.concat(preds, ignore_index=True)
    return BacktestResult(predictions, score_regression(predictions))


META_COLUMNS = {
    "pitcher",
    "player_name",
    "season",
    "target_season",
    "y_now",
    "y_next",
    "denom_next",
    "improved",
    "noise_mae",
    "n_train",
    "marcel_regression_n",
}


def regression_models(predictions: pd.DataFrame) -> list[str]:
    return [
        c
        for c in predictions.columns
        if c not in META_COLUMNS and not c.startswith("p_improve")
    ]


def classification_models(predictions: pd.DataFrame) -> list[str]:
    return [c for c in predictions.columns if c.startswith("p_improve")]


def score_regression(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    groups = [*predictions.groupby("target_season"), ("all", predictions)]
    for season, grp in groups:
        y = grp["y_next"].to_numpy()
        ss_tot = ((y - y.mean()) ** 2).sum()
        for model in regression_models(predictions):
            err = grp[model].to_numpy() - y
            rows.append(
                {
                    "target_season": season,
                    "model": model,
                    "n": len(grp),
                    "mae": np.abs(err).mean(),
                    "rmse": np.sqrt((err**2).mean()),
                    "r2": 1 - (err**2).sum() / ss_tot,
                }
            )
    return pd.DataFrame(rows)


def score_classification(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    groups = [*predictions.groupby("target_season"), ("all", predictions)]
    for season, grp in groups:
        for model in classification_models(predictions):
            constant = grp[model].nunique() == 1
            rows.append(
                {
                    "target_season": season,
                    "model": model,
                    "n": len(grp),
                    "brier": brier_score_loss(grp["improved"], grp[model]),
                    "auc": np.nan
                    if constant
                    else roc_auc_score(grp["improved"], grp[model]),
                }
            )
    return pd.DataFrame(rows)


def calibration_table(
    predictions: pd.DataFrame, model: str, n_bins: int = 5
) -> pd.DataFrame:
    """Mean predicted probability vs observed improvement rate, by quantile bin."""
    bins = pd.qcut(predictions[model], n_bins, duplicates="drop")
    return (
        predictions.groupby(bins, observed=True)
        .agg(
            n=("improved", "size"),
            predicted=(model, "mean"),
            observed=("improved", "mean"),
        )
        .reset_index(drop=True)
    )


def paired_bootstrap_mae_diff(
    predictions: pd.DataFrame,
    model: str,
    baseline: str = "marcel",
    n_boot: int = 2000,
    seed: int = config.RANDOM_SEED,
) -> dict[str, float]:
    """Bootstrap (resampling pitchers) the MAE difference model - baseline.

    Negative values mean the model beats the baseline. Resampling whole
    pitchers keeps a pitcher's correlated seasons together.
    """
    rng = np.random.default_rng(seed)
    diff = (predictions[model] - predictions["y_next"]).abs() - (
        predictions[baseline] - predictions["y_next"]
    ).abs()
    per_pitcher = diff.groupby(predictions["pitcher"]).agg(["sum", "size"])
    sums = per_pitcher["sum"].to_numpy()
    sizes = per_pitcher["size"].to_numpy()
    idx = rng.integers(0, len(sums), size=(n_boot, len(sums)))
    boots = sums[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    return {
        "mae_diff": float(diff.mean()),
        "ci_low": float(np.quantile(boots, 0.025)),
        "ci_high": float(np.quantile(boots, 0.975)),
        "p_model_better": float((boots < 0).mean()),
    }
