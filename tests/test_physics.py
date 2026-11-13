import numpy as np
import pytest

from conftest import make_flight_pitches
from sliderlab.pilot_b import calibrate, explore
from sliderlab.pilot_b import physics as ph


def _move(speed=85.0, spin=2500.0, axis=180.0, eff=1.0, **kw):
    v0 = ph.typical_release_velocity(np.array([speed]))
    return ph.predict_movement(
        v0, np.array([spin]), np.array([axis]), np.array([eff]), **kw
    )[0]


def test_no_spin_means_no_movement():
    assert np.allclose(_move(spin=0.0), 0.0, atol=0.05)


def test_gyro_spin_gives_only_a_small_late_glove_side_break():
    gyro, mixed = _move(eff=0.0), _move(eff=0.3, axis=90.0)
    assert 0 < gyro[0] < 4.0 and abs(gyro[1]) < 0.5
    assert np.hypot(*gyro) < np.hypot(*mixed)
    # A left-hander's gyro spin is the mirror image.
    assert _move(eff=0.0, gyro_sign=-1.0)[0] == pytest.approx(-gyro[0])


def test_backspin_lifts_and_sidespin_moves_sideways():
    hb, ivb = _move(axis=180.0)
    assert ivb > 10 and abs(hb) < 0.5
    hb, ivb = _move(axis=90.0)
    assert hb > 10 and abs(ivb) < 1.0


def test_mirrored_axis_mirrors_horizontal_movement():
    right, left = _move(axis=120.0), _move(axis=240.0)
    assert np.isclose(right[0], -left[0], atol=1e-6)
    assert np.isclose(right[1], left[1], atol=1e-6)


def test_more_spin_and_more_efficiency_mean_more_movement():
    assert _move(spin=2800)[1] > _move(spin=2200)[1]
    assert _move(eff=0.9)[1] > _move(eff=0.3)[1]


def test_thin_air_reduces_movement():
    assert _move(elevation_ft=5200.0)[1] < _move(elevation_ft=0.0)[1]
    assert ph.air_density_ratio(0.0) == pytest.approx(1.0)


def test_integrator_has_converged_at_default_step_count():
    assert np.allclose(_move(n_steps=12), _move(n_steps=96), atol=0.01)


def test_spin_vector_has_requested_magnitude_and_efficiency():
    v0 = ph.typical_release_velocity(np.array([88.0]), 0.02, -0.04)
    w = ph.spin_vector(v0, np.array([2400.0]), np.array([75.0]), np.array([0.4]))
    vhat = v0 / np.linalg.norm(v0)
    assert np.linalg.norm(w) == pytest.approx(2400 * ph.RPM_TO_RAD)
    transverse = np.linalg.norm(np.cross(w, vhat))
    assert transverse / np.linalg.norm(w) == pytest.approx(0.4)


def test_constant_acceleration_fit_recovers_a_parabola():
    n = 25
    t = np.linspace(0, 0.4, n)[:, None] * np.ones((1, 2))
    v, a = np.array([[3.0, -120.0, -4.0]] * 2), np.array([[5.0, 25.0, -20.0]] * 2)
    path = v[None] * t[..., None] + 0.5 * a[None] * t[..., None] ** 2
    v_fit, a_fit = ph.fit_constant_acceleration(t, path)
    assert np.allclose(v_fit, v) and np.allclose(a_fit, a)


def test_calibration_recovers_known_efficiency_and_offset(rng):
    truth = [(1, 2022, 0.30, 20.0, 300), (2, 2022, 0.55, -35.0, 300)]
    pitches = calibrate.prepare_pitches(make_flight_pitches(rng, truth))
    fitted = calibrate.fit_pitcher_parameters(pitches, ph.FlightParams())
    fitted = fitted.set_index("pitcher")
    for pitcher, _, eff, offset, _ in truth:
        assert fitted.loc[pitcher, "eff_m2"] == pytest.approx(eff, abs=0.026)
        assert fitted.loc[pitcher, "offset_m2"] == pytest.approx(offset, abs=1.5)


def test_drag_fit_recovers_known_coefficient(rng):
    params = ph.FlightParams(cd=0.31)
    pitches = calibrate.prepare_pitches(
        make_flight_pitches(rng, [(1, 2022, 0.4, 0.0, 400)], params=params)
    )
    assert calibrate.fit_drag_coefficient(pitches) == pytest.approx(0.31, abs=0.005)


def test_train_rows_come_before_test_rows(rng):
    pitches = calibrate.prepare_pitches(
        make_flight_pitches(rng, [(1, 2022, 0.4, 0.0, 200)])
    )
    assert pitches["is_train"].mean() == pytest.approx(calibrate.TRAIN_FRACTION)
    last_train = pitches.loc[pitches["is_train"], "game_date"].max()
    first_test = pitches.loc[~pitches["is_train"], "game_date"].min()
    assert last_train <= first_test


def test_novelty_is_larger_far_from_existing_profiles(rng):
    import pandas as pd

    profiles = pd.DataFrame(
        {
            "velo": rng.normal(85, 2, 200),
            "hb": rng.normal(6, 3, 200),
            "ivb": rng.normal(1, 3, 200),
        }
    )
    cands = pd.DataFrame({"velo": [85.0, 85.0], "hb": [6.0, 30.0], "ivb": [1.0, 20.0]})
    scores, threshold = explore.novelty(cands, profiles)
    assert scores[1] > threshold > scores[0]
