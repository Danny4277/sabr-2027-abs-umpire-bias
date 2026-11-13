import numpy as np
import pandas as pd
import pytest

from sliderlab.pilot_b import physics as ph
from sliderlab.pilot_c import outcome as oc
from sliderlab.pilot_c import recommend as rc


@pytest.fixture
def inputs():
    return pd.DataFrame(
        {
            "pitcher": [1, 2],
            "season": [2023, 2023],
            "release_speed": [85.0, 88.0],
            "hb_glove": [6.0, 3.0],
            "ivb": [1.0, 4.0],
            "spin_rate": [2500.0, 2300.0],
            "spin_axis": [110.0, 150.0],
            "efficiency": [0.3, 0.2],
            "axis_offset": [10.0, -5.0],
            "vx_ratio": [0.02, 0.01],
            "vz_ratio": [-0.03, -0.04],
        }
    )


def test_constraint_grid_contains_the_no_change_option():
    g = rc.Constraints().grid()
    same = g[(g.d_velo == 0) & (g.spin_scale == 1) & (g.d_axis == 0) & (g.d_eff == 0)]
    assert len(same) == 1


def test_no_change_candidate_reproduces_current_shape(inputs):
    cands = rc.pitcher_candidates(inputs, ph.FlightParams(), (1.1, 1.1))
    same = cands[
        (cands.d_velo == 0)
        & (cands.spin_scale == 1)
        & (cands.d_axis == 0)
        & np.isclose(cands.d_eff, 0)
    ].set_index("pitcher")
    for _, row in inputs.iterrows():
        got = same.loc[row.pitcher]
        assert got.hb_glove == pytest.approx(row.hb_glove, abs=1e-9)
        assert got.ivb == pytest.approx(row.ivb, abs=1e-9)


def test_candidates_stay_inside_velocity_limits(inputs):
    c = rc.Constraints()
    cands = rc.pitcher_candidates(inputs, ph.FlightParams(), (1.1, 1.1), c)
    assert len(cands) == len(inputs) * len(c.grid())
    delta = cands["release_speed"] - cands["pitcher"].map(
        inputs.set_index("pitcher")["release_speed"]
    )
    assert delta.min() >= c.velo_delta[0] - 1e-9
    assert delta.max() <= c.velo_delta[1] + 1e-9


def test_more_efficiency_means_more_total_movement(inputs):
    cands = rc.pitcher_candidates(inputs, ph.FlightParams(), (1.0, 1.0))
    one = cands[
        (cands.pitcher == 1)
        & (cands.d_velo == 0)
        & (cands.spin_scale == 1)
        & (cands.d_axis == 0)
    ].sort_values("d_eff")
    base = inputs.iloc[0]
    change = np.hypot(one.hb_glove - base.hb_glove, one.ivb - base.ivb).to_numpy()
    assert change[0] > 0 and change[-1] > 0 and np.isclose(change[len(change) // 2], 0)


def test_derived_features_follow_the_shape():
    df = pd.DataFrame(
        {
            "release_speed": [85.0],
            "hb_glove": [6.0],
            "ivb": [1.0],
            "fb_velo": [95.0],
            "fb_hb_glove": [-7.0],
            "fb_ivb": [16.0],
            "same_hand": [True],
        }
    )
    out = oc.add_derived(df)
    assert out.loc[0, ["velo_diff", "hb_diff", "ivb_diff"]].tolist() == [
        10.0,
        13.0,
        15.0,
    ]


def test_progress_is_positive_when_moving_toward_the_target():
    recs = pd.DataFrame(
        {
            "pitcher": [1, 2],
            "season": [2023, 2023],
            "current_release_speed": [85.0, 85.0],
            "current_hb_glove": [5.0, 5.0],
            "current_ivb": [0.0, 0.0],
            "whiff_rate": [0.3, 0.3],
            "swstr_rate": [0.15, 0.15],
            "rv100": [0.0, 0.0],
        }
    )
    for b in rc.BENCHMARKS:
        recs[f"{b}_release_speed"], recs[f"{b}_hb_glove"], recs[f"{b}_ivb"] = (
            85.0,
            10.0,
            0.0,
        )
    ps = pd.DataFrame(
        {
            "pitcher": [1, 2, 1, 2, 3, 4],
            "season": [2024, 2024, 2023, 2023, 2023, 2023],
            "eligible": True,
            "velo": [85.0, 85.0, 85.0, 85.0, 83.0, 88.0],
            "hb_glove": [9.0, 2.0, 5.0, 5.0, 3.0, 9.0],
            "ivb": [0.0, 0.0, 0.0, 0.0, 3.0, -2.0],
            "rv100": 0.5,
            "swstr_rate": 0.16,
            "whiff_rate": 0.33,
            "n_sliders": 400,
            "n_swings": 200,
        }
    )
    tab = rc.retrospective_table(recs, ps, through=2023).set_index("pitcher")
    assert tab.loc[1, "progress_individual"] > 0 > tab.loc[2, "progress_individual"]
    assert tab.loc[1, "d_rv100"] == pytest.approx(0.5)
