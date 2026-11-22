# SABR 2027: slider pilots and the ABS pitch-type bias study

This repository holds the research behind a SABR Analytics Conference 2027 submission. It started as three pilot studies on slider development (2018-2025 Statcast) and ended in a study of the first season of MLB's Automated Ball-Strike (ABS) challenge system.

**Submitted abstract (general track):** *Same Spot, Different Call: The Umpire's Pitch-Type Bias Survives the ABS Challenge System* ([text](reports/abs_abstract_final.md), [PDF](reports/Daniel_Hernandez_SABR_Abstract.pdf))

The notebooks are committed with their outputs, so every result can be read on GitHub without running anything.

| | Notebook | Question |
|---|---|---|
| **ABS** | [04_abs_pitch_shape](notebooks/04_abs_pitch_shape.ipynb) | Do umpires call the same spot differently by pitch type, before and after ABS? |
| | [05_abs_strategy](notebooks/05_abs_strategy.ipynb) | When should batters and catchers challenge, and where should pitchers aim? |
| | [06_abs_leverage](notebooks/06_abs_leverage.ipynb) | Do challenges, and the corrections they bring, concentrate on high-leverage calls? |
| | [07_abs_robustness](notebooks/07_abs_robustness.ipynb) | Do the results survive umpire controls, other leverage definitions, and both halves of 2026? |
| | [08_framing_controls](notebooks/08_framing_controls.ipynb) | Is catcher framing still worth runs under ABS? |
| **Pilots** | [00_shared_data](notebooks/00_shared_data.ipynb) | Shared slider dataset: counts, classification, missing values, thresholds |
| | [01_pilot_a_forecasting](notebooks/01_pilot_a_forecasting.ipynb) | Do changes in slider characteristics predict next-season performance? |
| | [02_pilot_b_flight_physics](notebooks/02_pilot_b_flight_physics.ipynb) | Can a physics model find plausible, unusual slider movement? |
| | [03_pilot_c_personalized](notebooks/03_pilot_c_personalized.ipynb) | Do individualized, physics-constrained recommendations beat conventional ones? |

## Latest results: the ABS study

Data: 671,958 taken pitches (called strike, ball or blocked ball) from 2025, before ABS, and 2026, the first challenge season, for batters who appear in both seasons.

### 1. A measurement trap: Statcast moved its plate location in 2026

Statcast reports `plate_x`/`plate_z` at the front of the plate through 2025 and at mid-plate from 2026. Back-propagating each pitch to its release point confirms this exactly (error 0.00 in on the right plane, about 1 in on the wrong one). Breaking balls drop more between the two planes (curveballs 1.5 in, four-seamers 0.7 in), so every 2025 pitch is moved to mid-plate along its own flight path.

| 50% called-strike boundary, 6-ft batter | Top edge | Bottom edge |
|---|---|---|
| Naive comparison (2025 left at front of plate) | −1.25 in (moves down) | −0.45 in (moves down) |
| Plane-corrected | −0.49 in | **+0.66 in (moves up)** |

The correction turns "the zone moved down" into "the zone tightened from both ends". [Lee, Han, Lee and Ko (arXiv, 2026)](https://arxiv.org/abs/2609.25525) apply the same correction.

### 2. The umpire's pitch-type bias survived ABS

Bias is called strikes above a location model (location in the batter's ABS zone, count, handedness), per 100 shadow-zone takes, with 95% game-level bootstrap intervals.

| Pitch type | Bottom edge 2025 | Bottom edge 2026 | Top edge 2025 | Top edge 2026 |
|---|---|---|---|---|
| Four-seam | −4.0 [−5.0, −3.1] | −2.9 [−3.6, −2.1] | +0.9 [−0.2, 1.9] | +0.9 [0.0, 1.7] |
| Slider | +3.0 [1.7, 4.0] | +1.9 [0.7, 3.0] | −0.9 [−2.5, 1.0] | −1.1 [−2.6, 0.4] |
| Sweeper | +4.4 [2.7, 5.9] | +4.4 [3.2, 5.5] | −1.1 [−3.1, 0.9] | −3.3 [−5.2, −1.2] |
| **Curveball** | **+8.9 [7.3, 10.5]** | **+7.8 [6.2, 9.3]** | **−8.2 [−10.2, −6.0]** | **−6.5 [−8.5, −4.6]** |

Low curveballs, sweepers and sliders get extra strikes and high curveballs get fewer. ABS barely changed this. The sides of the zone show almost no pitch-type bias.

### 3. Challenges fix high-leverage calls and leave the rest

A call's leverage is the swing in the batting team's win probability if a called strike became a ball. Ranking 2025 calls, the lowest 50% (under 0.85 percentage points) are low leverage and the highest 20% (over 1.95) are high leverage.

| | Low leverage | High leverage | Difference (95% CI) |
|---|---|---|---|
| Batters challenge called strike three (lowest vs highest leverage fifth) | 19% | 28% | |
| Fall in wrong strikes, 2025 → 2026 (shadow zone) | 39% | 53% | +13.7 pts [+10.0, +17.3] |
| Fall in wrong balls, 2025 → 2026 (shadow zone) | 1% | 23% | +22.3 pts [+14.8, +29.1] |
| Curveball bias at the bottom edge, 2026 | +9.2 | +2.3 | (2025: +11.1 vs +3.1) |
| Curveballs 0-3 in below the zone still called strikes, 2026 | 28% | 11% | four-seamers: 12% vs 9% |

### 4. Robustness and effect size

- **Umpire fixed effects** (home-plate umpires from the MLB Stats API): results unchanged.
- **Leverage definition:** holds for every cut point tried and for "two strikes or three balls with runners on". It does **not** hold for "late and close" game situations, so the mechanism is the count and runners behind a call, not the game situation.
- **Season halves:** no fading; the low- vs high-leverage gap was, if anything, wider in the second half of 2026.
- **Size:** wrong strikes left standing are worth about 36 runs per team-season (17 at low leverage), but the part due to pitch type is only about **1 run per team-season**.

### 5. Catcher framing and challenge strategy

- **Framing** (catcher, pitcher, umpire and batter effects fitted jointly, pitch type in the baseline): one standard deviation of framing for a regular catcher was worth **5.3 runs per season in 2025 [4.4, 6.3]** and **4.0 in 2026 [3.4, 4.7]**, a ratio of 0.76 [0.60, 0.97]. Ratings are repeatable (split-half r = 0.57-0.66; year to year r = 0.44). Framing estimates by leverage tier are too noisy to claim.
- **Challenges:** with a 0.20-run challenge cost, the break-even overturn probability is about 43-53% with two strikes or three balls and about 70% otherwise. Pitch type shifts the odds: a called strike that looks just low is overturned 22% of the time on curveballs and 14% on four-seamers.
- **Pitchers:** allowing for 4-8 in of command error, aiming to exploit the bias adds about 0.1 runs per 100 pitches in 0-0 counts and about 0.3 in 3-2 counts.

## Earlier work: three slider pilots (2018-2025)

All three pilots share 1,068,762 slider-family pitches and 2,102 eligible pitcher-seasons. 2025 was held out in each.

All three pilots share 1,068,762 slider-family pitches and 2,102 eligible pitcher-seasons. 2025 was held out in each.

### Pilot A: forecasting (1,061 season pairs, backtested on 2021-2025)

| Next-season target | Persistence | Marcel | Ridge: outcomes + shape | ...+ year-over-year changes |
|---|---|---|---|---|
| Whiff rate, MAE (pct. points) | 5.61 | 4.89 | **4.75** | 4.95 |
| CSW rate, MAE (pct. points) | 3.44 | 2.98 | 2.97 | 3.03 |
| Run value / 100, MAE (runs) | 1.36 | 0.98 | **0.96** | 0.96 |

- Learned models beat persistence and career averages in every season, and beat a tuned Marcel baseline only narrowly. The whiff-rate gain is 0.13 points (95% CI -0.28 to +0.01).
- **Adding year-over-year changes in slider shape did not improve any forecast.** That is a "not detectably" answer to the pilot's question.
- Predicting *who improves* reaches an out-of-time AUC of about 0.69 from outcome history alone; shape and change features do not add to it.
- Sampling noise alone is about 2.6 of the 4.8 points of whiff-rate error, so the ceiling for any forecaster is low.

### Pilot B: flight physics (709,345 sliders, 2021-2025)

| Held-out test | Baseline | Physics model |
|---|---|---|
| Single-pitch movement error, 2021-2024 | 3.27 in (pitcher's constant-acceleration mean) | **3.10 in** |
| Single-pitch movement error, 2025 holdout | 3.56 in | **3.28 in** |
| Next-season mean movement, 2022-2024, all pitchers | 2.15 in (assume last year's shape) | **1.85 in** |
| Same, pitchers whose slider changed > 3 in | 4.62 in | **3.78 in** |
| Next-season mean movement, 2025 holdout, all pitchers | 2.11 in | **1.71 in** |
| Same, pitchers whose slider changed > 3 in | 4.24 in | **3.09 in** |

- Physics needs a per-pitcher axis offset (seam-shifted wake and axis bias) to work; with spin efficiency alone it is worse than the baseline.
- At the single-pitch level a simple statistical adjustment does about as well (3.01 in and 3.22 in). Physics earns its place when a pitcher *changes* his slider: it tracks the new movement 18-27% better than assuming last year's shape.
- The release-condition search found 245 of 52,000 simulated profiles that are plausible, still sliders, and distinct from existing profiles. They sit at the edges of what pitchers already throw (for example 88-91 mph sliders that keep 6-11 inches of sweep), not in gaps in the middle.

### Pilot C: personalized recommendations (1,123 recommendations, 654 with a following season)

| Recommendation | Model-predicted gain vs current (runs / 100) | Pitchers who can reach it |
|---|---|---|
| League-average slider | -0.13 | 45% |
| Generic model optimum, no individual constraints | +1.02 | 13% |
| **Individualized, physics-constrained** | +1.03 | 100% |

- Individualized recommendations match the generic optimum's model score while staying physically reachable.
- **The retrospective test does not support them.** Pitchers who moved toward their individualized recommendation did not improve more the next season than pitchers who moved away (standardised slopes between -0.09 and +0.03, in 2021-2023 and in the 2025 holdout). Re-ranking by predicted swinging strikes, or aiming at the league-average or generic shape, does no better: every holdout interval includes zero.
- One signal survives: the swinging-strike model's predicted gain for the change a pitcher actually made tracks his real change in swinging-strike rate (slope +0.24, 95% CI 0.17 to 0.31, in development seasons; +0.17 in the holdout, where the interval just reaches zero).

Exact figures, intervals, and plots are in the notebooks and in [`reports/`](reports).

### Which pilot to take forward

| | Met its own success criterion? | Strength | Main risk for an abstract |
|---|---|---|---|
| A | Partly | Clean, leak-free backtest | The headline is a null result |
| B | Yes | A validated, held-out claim with a physical explanation | Cannot prescribe a grip |
| C | Plausibility yes, performance no | Most ambitious; honest evaluation design | Recommendations are not supported by what happened next |

Pilot B has the strongest evidence. A natural framing is *predicting what a slider will do after a planned change*, with Pilot C's retrospective test as the standard any recommendation system should have to pass.

## Limits

- Public Statcast has no grip or seam-orientation data, so no pilot can say *how* to throw a pitch.
- Statcast movement comes from a constant-acceleration fit. It is a measurement, not independent physical truth.
- Retrospective evidence is observational. Showing that pitchers improve after adopting a recommendation needs controlled testing.
- Statcast's spin axis was inferred from movement before 2020, so the physics work uses 2021 onward.
- ABS challenges are visible in public data only on pitches that end a plate appearance, so challenge behaviour is measured on called third strikes and ball fours.
- The ABS work covers one challenge season (2026). The leverage gradient in umpire bias already existed in 2025, so the study shows where the bias *remains*, not that ABS caused it.

## Running it

### Google Colab

Open a notebook from this repository in Colab (File > Open notebook > GitHub, with "Include private repos" ticked). If the repository is private, the first cell needs a GitHub token that can read it: create a fine-grained token with read-only *Contents* access to this repository and save it in Colab's **Secrets** panel as `GITHUB_TOKEN`. If the repository is made public, no token is needed.

The first run downloads about eight seasons of Statcast (20-40 minutes). The ABS notebooks (04-08) also need 2025-2026 pulls with extra columns in `data/raw_abs/` and `data/raw_abs_wp/`, plus home-plate umpires from the MLB Stats API; notebooks 04 and 06 describe the download. Set `USE_DRIVE = True` in the first cell to cache the data on Google Drive for later sessions.

### Locally

```bash
git clone https://github.com/Danny4277/sabr-2027-slider-pilots.git
cd sabr-2027-slider-pilots
python -m venv .venv && source .venv/bin/activate
make install        # pip install -e ".[dev]"
make data           # download Statcast and build the shared tables
make test lint
make notebooks      # re-execute all notebooks
```

## Layout

```
src/sliderlab/
  config.py            season window, slider family, thresholds, paths
  data/                download.py (Statcast -> parquet), prepare.py (shared tables)
  pilot_a/forecast.py  season-pair table, baselines, chronological backtest
  pilot_b/physics.py   drag + Magnus flight model
  pilot_b/calibrate.py fitting, held-out validation, season-transfer test
  pilot_b/explore.py   search for plausible, distinct profiles
  pilot_c/outcome.py   pitch-level run-value and swinging-strike models
  pilot_c/recommend.py candidates, benchmarks, retrospective evaluation
  pilot_c/pipeline.py  season-by-season orchestration
notebooks/             00-03: shared data and the three pilots; 04-08: ABS study
reports/               result tables (CSV) and figures written by the notebooks
tests/                 unit tests on synthetic data (no network)
```

## Design choices worth knowing

- **Slider family.** Statcast split sweepers (ST) and slurves (SV) out of the slider label over time, so all pilots use SL + ST + SV to keep "slider" stable across seasons.
- **Handedness.** Left-handers are mirrored, so positive horizontal movement always means glove side.
- **Eligibility.** A pitcher-season needs 200 sliders and 75 swings, scaled down for 2020.
- **No leakage.** Every model evaluated on season *T* is fitted on seasons before *T*. Tests assert this directly by scrambling future seasons and checking that earlier features and predictions do not move.
- **Data is never committed.** It is re-downloadable from Baseball Savant via [pybaseball](https://github.com/jldbc/pybaseball).

## Data source

Pitch-level data from MLB's [Baseball Savant](https://baseballsavant.mlb.com/csv-docs) Statcast search.

## License

Code is released under the [MIT License](LICENSE). Statcast data is not included; it is downloaded from Baseball Savant and subject to MLB's terms.
