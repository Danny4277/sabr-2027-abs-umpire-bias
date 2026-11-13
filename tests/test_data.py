from datetime import date

import numpy as np
import pandas as pd

from sliderlab import config
from sliderlab.data import download, prepare


def _raw(n=6):
    return pd.DataFrame(
        {
            "game_pk": [1] * n,
            "at_bat_number": range(n),
            "pitch_number": [1] * n,
            "game_date": pd.to_datetime(["2024-05-01"] * n),
            "game_type": ["R"] * (n - 1) + ["S"],
            "pitch_type": ["SL", "ST", "FF", "SL", "SV", "SL"],
            "p_throws": ["R", "L", "R", "L", "R", "R"],
            "stand": ["R", "R", "L", "L", "L", "R"],
            "pfx_x": [0.5, -0.5, -0.6, -0.4, 0.3, 0.5],
            "pfx_z": [0.1, 0.2, 1.3, 0.0, -0.2, 0.1],
            "release_pos_x": [-2.0, 2.0, -2.0, 2.0, -1.5, -2.0],
            "plate_x": [0.3, -0.3, 0.0, 0.1, 0.2, 0.3],
            "spin_axis": [100.0, 260.0, 210.0, 250.0, 90.0, 100.0],
            "zone": [5, 14, 2, 11, 9, 5],
            "description": [
                "swinging_strike",
                "ball",
                "called_strike",
                "foul",
                "hit_into_play",
                "ball",
            ],
        }
    )


def test_month_chunks_cover_one_season_without_overlap():
    chunks = download.month_chunks(2024)
    assert chunks[0][0] == date(2024, 3, 15)
    for (_, end), (start, _) in zip(chunks, chunks[1:], strict=False):
        assert start > end


def test_tidy_raw_keeps_regular_season_and_schema():
    tidy = download.tidy_raw(_raw())
    assert len(tidy) == 5  # spring-training row dropped
    assert list(tidy.columns) == list(config.RAW_COLUMNS)


def test_tidy_raw_drops_duplicate_pitches():
    raw = pd.concat([_raw(), _raw()])
    assert len(download.tidy_raw(raw)) == 5


def test_handedness_normalisation_mirrors_left_handers():
    out = prepare.add_pitch_columns(_raw())
    # A righty and a lefty slider breaking glove-side get the same sign.
    assert out.loc[0, "hb_glove"] > 0 and out.loc[1, "hb_glove"] > 0
    assert out.loc[0, "rel_side_arm"] > 0 and out.loc[1, "rel_side_arm"] > 0
    assert np.isclose(out.loc[1, "spin_axis_norm"], 100.0)


def test_outcome_flags():
    out = prepare.add_pitch_columns(_raw())
    assert out["is_whiff"].tolist()[:5] == [True, False, False, False, False]
    assert out["is_swing"].tolist()[:5] == [True, False, False, True, True]
    assert out.loc[3, "is_chase"] and not out.loc[0, "is_chase"]
    assert out["is_slider"].tolist()[:5] == [True, True, False, True, True]


def test_circular_mean_wraps_around_zero():
    assert np.isclose(prepare.circular_mean_deg(pd.Series([350.0, 10.0])), 0.0) or (
        np.isclose(prepare.circular_mean_deg(pd.Series([350.0, 10.0])), 360.0)
    )


def test_eligibility_scales_for_short_season():
    ps = pd.DataFrame(
        {"season": [2019, 2020], "n_sliders": [100, 100], "n_swings": [40, 40]}
    )
    assert prepare.is_eligible(ps).tolist() == [False, True]


def test_plain_dtypes_removes_nullable_types():
    df = pd.DataFrame(
        {"a": pd.array([1, None], dtype="Int64"), "b": pd.array([1, 2], dtype="Int64")}
    )
    out = prepare.plain_dtypes(df)
    assert out["a"].dtype == np.float64 and out["b"].dtype == np.int64
