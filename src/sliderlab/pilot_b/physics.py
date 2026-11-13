"""Pilot B: a simplified ball-flight model (gravity + drag + Magnus lift).

Coordinates follow Statcast: origin at the back tip of home plate, ``x``
toward the catcher's right, ``y`` toward the pitcher, ``z`` up. Lengths are
in feet and times in seconds. All functions are vectorised over pitches.

The equation of motion is

    dv/dt = -g z_hat  -  K Cd |v| v  +  K Cl(S) |v|^2 (w x v_hat) / |w x v_hat|

where ``K = rho A / (2 m)``, ``w`` is the spin vector (assumed constant in
flight), and ``S = r |w x v_hat| / |v|`` is the spin factor built from the
*transverse* spin only. Gyro spin (the component of ``w`` along the
velocity) produces no Magnus force. ``Cl(S)`` uses the form Nathan fitted to
wind-tunnel and tracking data, ``Cl = S / (2.32 S + 0.4)``.

What the model deliberately leaves out: seam-shifted-wake forces, spin
decay, wind, and day-to-day air density. Those show up as residuals.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

G = 32.174  # ft/s^2
BALL_RADIUS_FT = 9.125 / (2 * np.pi) / 12.0  # 9 1/8 in circumference
BALL_MASS_LB = 5.125 / 16.0
BALL_AREA_FT2 = np.pi * BALL_RADIUS_FT**2
AIR_DENSITY_SEA_LEVEL = 0.0740  # lb/ft^3 at roughly 75 F, 50% humidity
Y_START = 50.0  # Statcast reports initial velocity at y = 50 ft
Y_PLATE = 17.0 / 12.0  # front edge of home plate
MPH_TO_FPS = 5280.0 / 3600.0
RPM_TO_RAD = 2 * np.pi / 60.0

#: Approximate ballpark elevations (ft) for parks meaningfully above sea
#: level; everything else is treated as sea level. Only Coors Field changes
#: the air density enough to matter much.
PARK_ELEVATION_FT = {
    "COL": 5200.0,
    "AZ": 1080.0,
    "ARI": 1080.0,
    "ATL": 1000.0,
    "KC": 850.0,
    "MIN": 820.0,
    "PIT": 730.0,
    "CLE": 650.0,
    "MIL": 620.0,
    "DET": 600.0,
    "CHC": 600.0,
    "CWS": 600.0,
    "TEX": 550.0,
    "CIN": 500.0,
    "STL": 450.0,
}


def air_density_ratio(elevation_ft):
    """Standard-atmosphere density relative to sea level."""
    elevation_ft = np.asarray(elevation_ft, dtype=float)
    return (1.0 - 6.8756e-6 * elevation_ft) ** 4.2559


def drag_constant(elevation_ft=0.0):
    """``K = rho A / (2 m)`` in 1/ft."""
    rho = AIR_DENSITY_SEA_LEVEL * air_density_ratio(elevation_ft)
    return 0.5 * rho * BALL_AREA_FT2 / BALL_MASS_LB


def lift_coefficient(spin_factor, scale: float = 1.0):
    """Lift coefficient as a function of the (transverse) spin factor."""
    s = np.asarray(spin_factor, dtype=float)
    return scale * s / (2.32 * s + 0.4)


@dataclass(frozen=True)
class FlightParams:
    """Global aerodynamic parameters."""

    cd: float = 0.34
    cl_scale: float = 1.0


# --------------------------------------------------------------------------
# Spin vector
# --------------------------------------------------------------------------
def _unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def force_direction(v0, spin_axis_deg, axis_offset_deg=0.0):
    """Unit direction of the Magnus force at release.

    Statcast's clock-face ``spin_axis`` (180 = pure backspin) implies a
    Magnus force pointing along ``(sin a, -cos a)`` in the x-z plane. That
    direction is made exactly perpendicular to the initial velocity.
    ``axis_offset_deg`` rotates it, which is how a pitcher-specific
    seam-shifted-wake deflection is represented.
    """
    a = np.deg2rad(np.asarray(spin_axis_deg, float) + axis_offset_deg)
    d = np.stack([np.sin(a), np.zeros_like(a), -np.cos(a)], axis=-1)
    vhat = _unit(np.asarray(v0, float))
    d = d - (d * vhat).sum(-1, keepdims=True) * vhat
    return _unit(d)


def spin_vector(
    v0, spin_rpm, spin_axis_deg, efficiency, axis_offset_deg=0.0, gyro_sign=1.0
):
    """Spin vector (rad/s) with the requested transverse/gyro split.

    ``efficiency`` is the fraction of total spin that is transverse
    ("active"). The remainder is gyro spin along the direction of travel.

    ``gyro_sign`` is +1 for a right-hander's slider (a right-handed spiral,
    spin vector pointing toward the plate) and -1 for a left-hander's. Gyro
    spin produces no force at release, but as gravity bends the path the
    spin axis and the velocity stop being parallel, which gives a gyro
    slider its small late glove-side break. The sign decides its direction.
    """
    vhat = _unit(np.asarray(v0, float))
    d = force_direction(v0, spin_axis_deg, axis_offset_deg)
    eff = np.clip(np.asarray(efficiency, float), 0.0, 1.0)[..., None]
    omega = np.asarray(spin_rpm, float)[..., None] * RPM_TO_RAD
    gyro = np.asarray(gyro_sign, float)[..., None] * np.sqrt(1.0 - eff**2)
    transverse = np.cross(vhat, d)  # (transverse x vhat) == d
    return omega * (eff * transverse + gyro * vhat)


# --------------------------------------------------------------------------
# Integration
# --------------------------------------------------------------------------
def _acceleration(v, w, k, params: FlightParams):
    speed = np.linalg.norm(v, axis=-1, keepdims=True)
    vhat = v / speed
    w_cross = np.cross(w, vhat)
    w_perp = np.linalg.norm(w_cross, axis=-1, keepdims=True)
    safe = np.maximum(w_perp, 1e-9)
    cl = lift_coefficient(BALL_RADIUS_FT * w_perp / speed, params.cl_scale)
    acc = -k * params.cd * speed * v + k * cl * speed**2 * (w_cross / safe)
    acc[..., 2] -= G
    return acc


def flight_time(vy0, k, cd):
    """Time from y = 50 ft to the plate under drag along ``y`` only.

    Closed form for ``dv/dt = -k cd v^2``; lateral motion changes this by
    well under a millisecond, which is enough for choosing the step size.
    """
    kc = np.asarray(k, float) * cd
    dist = Y_START - Y_PLATE
    return (np.exp(kc * dist) - 1.0) / (kc * np.abs(vy0))


def simulate(
    v0, w, params: FlightParams = FlightParams(), elevation_ft=0.0, n_steps: int = 24
):
    """Integrate the trajectory with RK4 from y = 50 ft to the plate.

    Returns ``(t, pos)`` where ``t`` has shape ``(n_steps + 1, N)`` and
    ``pos`` has shape ``(n_steps + 1, N, 3)``, measured from the y = 50 ft
    point (so ``pos[0]`` is zero).
    """
    v = np.array(v0, dtype=float)
    w = np.asarray(w, dtype=float)
    k = np.broadcast_to(drag_constant(elevation_ft), v.shape[:-1])[..., None]
    total = flight_time(v[..., 1], k[..., 0], params.cd)
    dt = (total / n_steps)[..., None]

    pos = np.zeros_like(v)
    path = np.empty((n_steps + 1, *v.shape))
    path[0] = pos
    for i in range(n_steps):
        k1 = _acceleration(v, w, k, params)
        k2 = _acceleration(v + 0.5 * dt * k1, w, k, params)
        k3 = _acceleration(v + 0.5 * dt * k2, w, k, params)
        k4 = _acceleration(v + dt * k3, w, k, params)
        pos = pos + dt * v + dt**2 / 6.0 * (k1 + k2 + k3)
        v = v + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        path[i + 1] = pos
    t = np.linspace(0.0, 1.0, n_steps + 1)[:, None] * total[None, ...]
    return t, path


def fit_constant_acceleration(t, path):
    """Least-squares quadratic fit of each coordinate, as Statcast publishes.

    Returns ``(v0_fit, a_fit)``, each ``(N, 3)``: the "9-parameter" summary
    (minus position) of the simulated trajectory.
    """
    n = t.shape[0]
    tau = np.linspace(0.0, 1.0, n)
    design = np.stack([np.ones(n), tau, 0.5 * tau**2], axis=1)
    pinv = np.linalg.pinv(design)  # (3, n), shared by all pitches
    coef = np.einsum("cn,npk->cpk", pinv, path)
    total = t[-1][..., None]
    return coef[1] / total, coef[2] / total**2


# --------------------------------------------------------------------------
# Movement
# --------------------------------------------------------------------------
def movement_from_9p(v0, a):
    """Spin-induced movement (inches) implied by a constant-acceleration fit.

    The acceleration is split into gravity, a drag part anti-parallel to the
    mean velocity, and the remainder. That remainder, acting over the flight
    from y = 50 ft to the plate, is the movement ``(horizontal, vertical)``.
    The identical formula is applied to Statcast's fit and to the simulated
    one, so the two are compared like for like.
    """
    v0 = np.asarray(v0, float)
    a = np.asarray(a, float)
    vy0, ay = v0[..., 1], a[..., 1]
    vyf = -np.sqrt(vy0**2 - 2.0 * ay * (Y_START - Y_PLATE))
    t = (vyf - vy0) / ay
    vbar = v0 + 0.5 * a * t[..., None]
    speed = np.linalg.norm(vbar, axis=-1)
    # Gravity is removed first so it is not mistaken for drag on a pitch
    # that is travelling downhill.
    a_no_g = a + np.array([0.0, 0.0, G])
    a_drag = -(a_no_g * vbar).sum(-1) / speed
    ax_m = a[..., 0] + a_drag * vbar[..., 0] / speed
    az_m = a[..., 2] + a_drag * vbar[..., 2] / speed + G
    scale = 0.5 * t**2 * 12.0
    return np.stack([ax_m * scale, az_m * scale], axis=-1)


def predict_movement(
    v0,
    spin_rpm,
    spin_axis_deg,
    efficiency,
    axis_offset_deg=0.0,
    params: FlightParams = FlightParams(),
    elevation_ft=0.0,
    n_steps: int = 24,
    return_fit: bool = False,
    gyro_sign=1.0,
):
    """Release conditions -> movement in inches, via simulate-then-fit."""
    w = spin_vector(v0, spin_rpm, spin_axis_deg, efficiency, axis_offset_deg, gyro_sign)
    t, path = simulate(v0, w, params, elevation_ft, n_steps)
    v0_fit, a_fit = fit_constant_acceleration(t, path)
    move = movement_from_9p(v0_fit, a_fit)
    return (move, v0_fit, a_fit) if return_fit else move


def typical_release_velocity(speed_mph, vx_ratio=0.0, vz_ratio=-0.035):
    """Velocity vector at y = 50 ft for a pitch of the given speed.

    ``vx_ratio`` and ``vz_ratio`` are ``vx / |vy|`` and ``vz / |vy|``; the
    defaults describe a typical slightly-downward pitch.
    """
    speed = np.asarray(speed_mph, float) * MPH_TO_FPS
    vx_ratio = np.broadcast_to(np.asarray(vx_ratio, float), speed.shape)
    vz_ratio = np.broadcast_to(np.asarray(vz_ratio, float), speed.shape)
    vy = -speed / np.sqrt(1.0 + vx_ratio**2 + vz_ratio**2)
    return np.stack([-vy * vx_ratio, vy, -vy * vz_ratio], axis=-1)
