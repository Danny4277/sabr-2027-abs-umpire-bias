"""Project-wide constants shared by all three pilots.

Keeping the season window, pitch-family definition, and eligibility
thresholds in one place is what makes the three pilots comparable: each
one reads the same pitches, classified the same way.
"""

from __future__ import annotations

import os
from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
#: Set SLIDERLAB_DATA_DIR to keep data elsewhere (for example on Google
#: Drive, so a Colab runtime does not have to download it again).
DATA_DIR = Path(os.environ.get("SLIDERLAB_DATA_DIR", REPO_ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = REPO_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

# --------------------------------------------------------------------------
# Season window
# --------------------------------------------------------------------------
FIRST_SEASON = 2018
LAST_SEASON = 2025
SEASONS = tuple(range(FIRST_SEASON, LAST_SEASON + 1))
#: Final holdout. Nothing from this season may be used to fit or tune.
HOLDOUT_SEASON = 2025
#: 2020 was a 60-game season; sample-size thresholds are scaled by this.
SHORT_SEASONS = {2020: 60 / 162}

# --------------------------------------------------------------------------
# Pitch classification
# --------------------------------------------------------------------------
#: Statcast split "sweeper" (ST) and "slurve" (SV) out of the slider (SL)
#: label, and the split was not applied uniformly to every historical season.
#: Treating SL alone as "the slider" would therefore change meaning across
#: years. The slider *family* is stable across the whole window.
SLIDER_FAMILY = ("SL", "ST", "SV")
FASTBALL_TYPES = ("FF", "SI", "FC")

# --------------------------------------------------------------------------
# Outcome definitions (same as the original exploratory notebook)
# --------------------------------------------------------------------------
SWING_DESCRIPTIONS = (
    "swinging_strike",
    "swinging_strike_blocked",
    "foul",
    "foul_tip",
    "hit_into_play",
    "foul_bunt",
    "missed_bunt",
)
WHIFF_DESCRIPTIONS = (
    "swinging_strike",
    "swinging_strike_blocked",
    "missed_bunt",
)
CALLED_STRIKE_DESCRIPTIONS = ("called_strike",)

# --------------------------------------------------------------------------
# Eligibility thresholds for a pitcher-season to enter the modelling tables.
# Fixed after inspecting sample sizes in notebooks/00_shared_data.ipynb.
# --------------------------------------------------------------------------
MIN_SLIDERS = 200
MIN_SLIDER_SWINGS = 75

# --------------------------------------------------------------------------
# Columns kept from the raw Statcast export
# --------------------------------------------------------------------------
RAW_COLUMNS = (
    # identity / keys
    "game_pk",
    "game_date",
    "game_year",
    "game_type",
    "at_bat_number",
    "pitch_number",
    "pitcher",
    "batter",
    "player_name",
    "p_throws",
    "stand",
    "home_team",
    "age_pit",
    # pitch characteristics
    "pitch_type",
    "release_speed",
    "effective_speed",
    "release_spin_rate",
    "spin_axis",
    "arm_angle",
    # release conditions and trajectory fit
    "release_pos_x",
    "release_pos_y",
    "release_pos_z",
    "release_extension",
    "vx0",
    "vy0",
    "vz0",
    "ax",
    "ay",
    "az",
    # movement and location
    "pfx_x",
    "pfx_z",
    "plate_x",
    "plate_z",
    "sz_top",
    "sz_bot",
    "zone",
    # outcomes
    "description",
    "events",
    "type",
    "bb_type",
    "launch_speed",
    "launch_angle",
    "estimated_woba_using_speedangle",
    "woba_value",
    "woba_denom",
    "delta_run_exp",
    # context
    "balls",
    "strikes",
    "outs_when_up",
    "inning",
    "n_thruorder_pitcher",
)

PITCH_KEYS = ("game_pk", "at_bat_number", "pitch_number")

RANDOM_SEED = 2027
