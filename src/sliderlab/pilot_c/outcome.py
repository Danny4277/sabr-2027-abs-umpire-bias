"""Pilot C: pitch-level outcome models for sliders.

Two gradient-boosted models are trained on historical slider pitches:

* expected run value of the pitch (from the pitcher's side), and
* probability of a swinging strike.

Inputs describe the pitch's *shape* in the context of who threw it (release
point and fastball) plus count and platoon. Pitch location is deliberately
excluded: a recommendation is about what the pitch does, not where one
particular pitch ended up.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, LGBMRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from sliderlab import config

SHAPE = ["release_speed", "hb_glove", "ivb"]
PITCHER_CONTEXT = [
    "rel_side_arm",
    "release_pos_z",
    "release_extension",
    "fb_velo",
    "fb_hb_glove",
    "fb_ivb",
]
DERIVED = ["velo_diff", "hb_diff", "ivb_diff"]
GAME_CONTEXT = ["same_hand", "balls", "strikes"]
FEATURES = SHAPE + PITCHER_CONTEXT + DERIVED + GAME_CONTEXT


def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    """Fastball-relative shape; recomputed whenever the shape is changed."""
    out = df.copy()
    out["velo_diff"] = out["fb_velo"] - out["release_speed"]
    out["hb_diff"] = out["hb_glove"] - out["fb_hb_glove"]
    out["ivb_diff"] = out["fb_ivb"] - out["ivb"]
    out["same_hand"] = out["same_hand"].astype(float)
    return out


def model_frame(sliders: pd.DataFrame) -> pd.DataFrame:
    """Rows usable for outcome modelling, with targets attached."""
    df = add_derived(sliders)
    df = df.dropna(subset=[*SHAPE, *PITCHER_CONTEXT, "delta_run_exp"]).copy()
    df["run_value"] = -df["delta_run_exp"]  # positive = good for the pitcher
    df["swstr"] = df["is_whiff"].astype(int)
    return df


@dataclass
class OutcomeModels:
    run_value: LGBMRegressor
    swstr: LGBMClassifier
    last_train_season: int

    def score(self, frame: pd.DataFrame) -> pd.DataFrame:
        """Predicted run value per 100 pitches and swinging-strike rate."""
        x = frame[FEATURES]
        return pd.DataFrame(
            {
                "xrv100": 100.0 * self.run_value.predict(x),
                "xswstr": self.swstr.predict_proba(x)[:, 1],
            },
            index=frame.index,
        )


_GBM = dict(
    n_estimators=400,
    learning_rate=0.04,
    num_leaves=31,
    min_child_samples=300,
    subsample=0.8,
    subsample_freq=1,
    colsample_bytree=0.8,
    reg_lambda=10.0,
    random_state=config.RANDOM_SEED,
    verbose=-1,
)


def fit_outcome_models(frame: pd.DataFrame, last_train_season: int) -> OutcomeModels:
    """Fit both models on every season up to ``last_train_season``."""
    train = frame[frame["season"] <= last_train_season]
    rv = LGBMRegressor(**_GBM).fit(train[FEATURES], train["run_value"])
    sw = LGBMClassifier(**_GBM).fit(train[FEATURES], train["swstr"])
    return OutcomeModels(rv, sw, last_train_season)


# --------------------------------------------------------------------------
# Held-out predictive performance
# --------------------------------------------------------------------------
def _context_table(train: pd.DataFrame, target: str) -> pd.Series:
    return train.groupby(GAME_CONTEXT)[target].mean().rename("pred")


def _context_predict(table: pd.Series, test: pd.DataFrame, default: float):
    pred = test[GAME_CONTEXT].merge(table.reset_index(), on=GAME_CONTEXT, how="left")[
        "pred"
    ]
    return pred.fillna(default).to_numpy()


def evaluate_holdout(
    frame: pd.DataFrame,
    models: OutcomeModels,
    test_season: int,
    min_pitches: int = config.MIN_SLIDERS,
) -> dict[str, pd.DataFrame]:
    """Compare the boosted models with simpler ones on an unseen season.

    Returns pitch-level scores and pitcher-level agreement. The
    "context only" baseline knows the count and platoon but nothing about
    the pitch, so any gain over it is information carried by pitch shape.
    """
    train = frame[frame["season"] <= models.last_train_season]
    test = frame[frame["season"] == test_season].copy()

    linear_sw = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500)).fit(
        train[FEATURES], train["swstr"]
    )
    linear_rv = make_pipeline(StandardScaler(), Ridge(alpha=10.0)).fit(
        train[FEATURES], train["run_value"]
    )
    gbm = models.score(test)
    preds = {
        "context only": (
            _context_predict(
                _context_table(train, "swstr"), test, train["swstr"].mean()
            ),
            _context_predict(
                _context_table(train, "run_value"), test, train["run_value"].mean()
            ),
        ),
        "linear": (
            linear_sw.predict_proba(test[FEATURES])[:, 1],
            linear_rv.predict(test[FEATURES]),
        ),
        "gradient boosting": (
            gbm["xswstr"].to_numpy(),
            gbm["xrv100"].to_numpy() / 100.0,
        ),
    }

    pitch_rows, pitcher_rows = [], []
    for name, (p_sw, p_rv) in preds.items():
        pitch_rows.append(
            {
                "model": name,
                "n_pitches": len(test),
                "swstr_log_loss": log_loss(
                    test["swstr"], np.clip(p_sw, 1e-6, 1 - 1e-6)
                ),
                "run_value_rmse": float(
                    np.sqrt(np.mean((p_rv - test["run_value"]) ** 2))
                ),
            }
        )
        grouped = (
            test.assign(p_sw=p_sw, p_rv=p_rv)
            .groupby("pitcher")
            .agg(
                n=("swstr", "size"),
                swstr=("swstr", "mean"),
                p_sw=("p_sw", "mean"),
                rv=("run_value", "mean"),
                p_rv=("p_rv", "mean"),
            )
        )
        grouped = grouped[grouped["n"] >= min_pitches]
        pitcher_rows.append(
            {
                "model": name,
                "n_pitchers": len(grouped),
                "swstr_corr": grouped["swstr"].corr(grouped["p_sw"]),
                "run_value_corr": grouped["rv"].corr(grouped["p_rv"]),
            }
        )
    return {"pitch": pd.DataFrame(pitch_rows), "pitcher": pd.DataFrame(pitcher_rows)}


def context_weights(frame: pd.DataFrame) -> pd.DataFrame:
    """League frequency of each (platoon, count) in which sliders are thrown."""
    w = frame.groupby(GAME_CONTEXT).size().rename("weight").reset_index()
    w["weight"] = w["weight"] / w["weight"].sum()
    return w
