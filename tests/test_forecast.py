import numpy as np
import pytest

from sliderlab.pilot_a import forecast as fc


def test_pairs_link_consecutive_seasons(pitcher_seasons):
    tab = fc.build_forecast_table(pitcher_seasons, "whiff_rate")
    assert (tab["target_season"] == tab["season"] + 1).all()
    row = tab.iloc[0]
    actual = pitcher_seasons.query(
        "pitcher == @row.pitcher and season == @row.target_season"
    )["whiff_rate"].iloc[0]
    assert row["y_next"] == pytest.approx(actual)


def test_ineligible_next_season_is_dropped(pitcher_seasons):
    ps = pitcher_seasons.copy()
    ps.loc[(ps["pitcher"] == 0) & (ps["season"] == 2021), "eligible"] = False
    tab = fc.build_forecast_table(ps, "whiff_rate")
    seasons = set(tab.loc[tab["pitcher"] == 0, "season"])
    assert 2020 not in seasons and 2021 not in seasons


def test_features_do_not_depend_on_future_seasons(pitcher_seasons):
    """Scrambling everything after season t must leave season-t features alone."""
    future = pitcher_seasons["season"] > 2021
    scrambled = pitcher_seasons.copy()
    cols = ["whiff_rate", "csw_rate", "rv100", "velo", "hb_glove", "n_swings"]
    scrambled.loc[future, cols] = scrambled.loc[future, cols].to_numpy()[::-1]

    features = fc.FEATURE_SETS["outcomes+shape+changes"]
    a = fc.build_forecast_table(pitcher_seasons, "whiff_rate").query("season <= 2020")
    b = fc.build_forecast_table(scrambled, "whiff_rate").query("season <= 2020")
    np.testing.assert_allclose(
        a[features].to_numpy(float), b[features].to_numpy(float), equal_nan=True
    )


def test_marcel_shrinks_toward_league_mean(pitcher_seasons):
    light = fc.marcel_projection(pitcher_seasons, "whiff_rate", regression_n=1.0)
    heavy = fc.marcel_projection(pitcher_seasons, "whiff_rate", regression_n=1e7)
    # With overwhelming regression everyone gets that season's league mean.
    assert heavy.groupby(pitcher_seasons["season"]).std().max() < 1e-4
    assert light.std() > 10 * heavy.std()
    assert heavy.mean() == pytest.approx(pitcher_seasons["whiff_rate"].mean(), abs=0.02)


def test_career_mean_matches_manual_calculation(pitcher_seasons):
    cm = fc.career_mean(pitcher_seasons, "whiff_rate")
    one = pitcher_seasons[pitcher_seasons["pitcher"] == 3].sort_values("season")
    through = one[one["season"] <= 2020]
    expected = np.average(through["whiff_rate"], weights=through["n_swings"])
    idx = one.index[one["season"] == 2020][0]
    assert cm.loc[idx] == pytest.approx(expected)


def test_backtest_only_trains_on_the_past(pitcher_seasons):
    result = fc.backtest(pitcher_seasons, "whiff_rate", test_seasons=(2023, 2024))
    preds = result.predictions
    assert set(preds["target_season"]) == {2023, 2024}
    # 2018-2022 gives four training pairs per pitcher for target 2023.
    assert preds.loc[preds["target_season"] == 2023, "n_train"].iloc[0] == 4 * 120

    # Changing a later season must not change earlier predictions.
    altered = pitcher_seasons.copy()
    altered.loc[altered["season"] == 2024, "whiff_rate"] = 0.9
    again = fc.backtest(altered, "whiff_rate", test_seasons=(2023,)).predictions
    first = preds[preds["target_season"] == 2023]
    np.testing.assert_allclose(first["marcel"], again["marcel"])
    np.testing.assert_allclose(
        first["ridge[outcomes+shape+changes]"], again["ridge[outcomes+shape+changes]"]
    )


def test_talent_signal_beats_league_mean_on_synthetic_data(pitcher_seasons):
    scores = fc.backtest(pitcher_seasons, "whiff_rate", test_seasons=(2024,)).scores
    mae = scores[scores["target_season"] == "all"].set_index("model")["mae"]
    assert mae["marcel"] < mae["league_mean"]
    assert mae["marcel"] < mae["persistence"]


def test_bootstrap_interval_contains_point_estimate(pitcher_seasons):
    preds = fc.backtest(pitcher_seasons, "whiff_rate", test_seasons=(2024,)).predictions
    out = fc.paired_bootstrap_mae_diff(preds, "persistence", n_boot=300)
    assert out["ci_low"] <= out["mae_diff"] <= out["ci_high"]
    assert out["mae_diff"] > 0  # persistence is worse than Marcel here
