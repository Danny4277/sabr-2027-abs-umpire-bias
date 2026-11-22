# SABR 2027 slider pilots

Three pilot studies on one question: **how can a team make better slider-development decisions?** Each pilot was run on real Statcast data (2018-2025) so the final research topic for a SABR Analytics Conference abstract can be chosen on evidence.

| | Pilot | Question | Notebook |
|---|---|---|---|
| | Shared data | Counts, pitch classification, missing values, thresholds | [00_shared_data](notebooks/00_shared_data.ipynb) |
| A | Forecasting | Do changes in slider characteristics predict next-season performance? | [01_pilot_a_forecasting](notebooks/01_pilot_a_forecasting.ipynb) |
| B | Flight physics | Can a physics model find plausible, unusual slider movement? | [02_pilot_b_flight_physics](notebooks/02_pilot_b_flight_physics.ipynb) |
| C | Personalized ML | Do individualized, physics-constrained recommendations beat conventional ones? | [03_pilot_c_personalized](notebooks/03_pilot_c_personalized.ipynb) |

The notebooks are committed with their outputs, so results can be read on GitHub without running anything.

## Results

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

## Submitted research: ABS pitch-type bias

After the three pilots, the submitted SABR 2027 abstract (general track) studies the 2026 ABS challenge system:
**"Same Spot, Different Call: The Umpire's Pitch-Type Bias Survives the ABS Challenge System"**
([text](reports/abs_abstract_final.md), [PDF](reports/Daniel_Hernandez_SABR_Abstract.pdf)).

| Notebook | What it does |
|---|---|
| [04_abs_pitch_shape](notebooks/04_abs_pitch_shape.ipynb) | Location-plane correction (front vs mid-plate), umpire pitch-type bias 2025 vs 2026 |
| [05_abs_strategy](notebooks/05_abs_strategy.ipynb) | Challenge break-even rule and pitcher aim maps |
| [06_abs_leverage](notebooks/06_abs_leverage.ipynb) | Call leverage; where challenges and corrections concentrate |
| [07_abs_robustness](notebooks/07_abs_robustness.ipynb) | Umpire fixed effects, leverage definitions, season halves, effect size |
| [08_framing_controls](notebooks/08_framing_controls.ipynb) | Catcher framing with pitch-type, pitcher, umpire and batter controls, with confidence intervals |

These notebooks read 2025-2026 Statcast pulls in `data/raw_abs/` and `data/raw_abs_wp/` (not committed; re-downloadable).

## What these pilots cannot show

- Public Statcast has no grip or seam-orientation data, so no pilot can say *how* to throw a pitch.
- Statcast movement comes from a constant-acceleration fit. It is a measurement, not independent physical truth.
- Retrospective evidence is observational. Showing that pitchers improve after adopting a recommendation needs controlled testing.
- Statcast's spin axis was inferred from movement before 2020, so the physics work uses 2021 onward.

## Running it

### Google Colab

Open a notebook from this repository in Colab (File > Open notebook > GitHub, with "Include private repos" ticked). Because the repository is private, the first cell needs a GitHub token that can read it: create a fine-grained token with read-only *Contents* access to this repository and save it in Colab's **Secrets** panel as `GITHUB_TOKEN`. If the repository is made public, no token is needed.

The first run downloads about eight seasons of Statcast (20-40 minutes). Set `USE_DRIVE = True` in the first cell to cache the data on Google Drive for later sessions.

### Locally

```bash
git clone https://github.com/Danny4277/sabr-2027-slider-pilots.git
cd sabr-2027-slider-pilots
python -m venv .venv && source .venv/bin/activate
make install        # pip install -e ".[dev]"
make data           # download Statcast and build the shared tables
make test lint
make notebooks      # re-execute all four notebooks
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
notebooks/             one per pilot plus the shared-data check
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
