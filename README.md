<div align="center">

# ⚾ Same Spot, Different Call

### The umpire's pitch-type bias survives the ABS challenge system

*Research for the 2027 SABR Analytics Conference · Daniel Hernandez*

![SABR 2027](https://img.shields.io/badge/SABR%20Analytics-2027-1f4e79)
![Data](https://img.shields.io/badge/data-Statcast%202018--2026-c8102e)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![License](https://img.shields.io/badge/license-MIT-2e7d32)

</div>

---

## 🧢 The pitch

In 2026, Major League Baseball introduced the **Automated Ball-Strike (ABS) challenge system**. Umpires still call every pitch, but each team gets two challenges a game, and Hawk-Eye decides who was right.

You'd expect that to clean up the strike zone. It mostly did, with one exception: **umpires still call the same spot differently depending on what pitch was thrown.** A curveball just below the zone gets called a strike far more often than a fastball in the exact same place, and that was as true in 2026 as it was in 2025. The bias survives because teams save their two challenges for big moments, so the everyday calls where it lives almost never get reviewed.

That raises two questions for what comes next:

1. ⚖️ **Are two challenges per team enough** to fix the problem ABS was introduced to solve?
2. 🎯 **Could pitchers exploit the bias more deliberately?**

---

## 📊 Box score

| | |
|---|---|
| ⚾ **Pitches studied** | 671,958 taken pitches, 2025 (before ABS) and 2026 (first ABS season) |
| 🎯 **Low curveballs, extra strikes** | **+8.9** per 100 close pitches in 2025, **+7.8** in 2026 |
| 🔺 **High curveballs, fewer strikes** | **−8.2** per 100 in 2025, **−6.5** in 2026 |
| 📣 **Wrong ball calls fixed** | **23%** fewer on high-leverage calls, only **1%** fewer on low-leverage ones |
| 💰 **What the bias is worth to pitchers** | About **1 run** per team per season |
| 🧤 **What catcher framing is still worth** | About **4 runs** per season for a 1-SD framer (5.3 in 2025) |

---

## 📝 The abstract

> Submitted to the **2027 SABR Analytics Conference, general track** · [PDF](reports/Daniel_Hernandez_SABR_Abstract.pdf) · [text with sources](reports/abs_abstract_final.md)

**Same Spot, Different Call: The Umpire's Pitch-Type Bias Survives the ABS Challenge System**

Throughout baseball’s eras, umpires have been known to show biases when calling balls and strikes, often described as more pitcher or batter friendly. In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team may challenge two calls per game, which Hawk-Eye then rules on. With every call open to review, one might expect this bias to disappear. This study asks whether umpires still call the same location differently by pitch type, and whether challenges leave that bias in place.

Umpires' zones have long been known to shift with the count (Walsh, The Hardball Times, 2010). Under ABS, the called zone shrank (Clemens, FanGraphs, 2026), and Lee, Han, Lee and Ko (arXiv, 2026) found that miscalls fell for every pitch type but least for curveballs. To my knowledge, no study has measured whether umpires favor certain pitch types at the same location, or where challenges leave such a bias intact. I hypothesized that the bias exists and persists with the current rules.

Using public Statcast data, I compared about 672,000 taken pitches from 2025, before ABS, and 2026. I re-projected 2025 pitch locations to mid-plate, matching Statcast's 2026 measurement plane. I modeled each called strike from location, count and handedness, and measured bias as called strikes above that model by pitch type. A call's leverage was defined as the swing in the batting team's win probability if a strike became a ball. Ranking all 2025 calls by this swing, the lowest 50% (under 0.85 percentage points) were classed as low leverage and the highest 20% (over 1.95) as high leverage.

At the same spot near the bottom edge of the strike zone, curveballs received 8.9 extra strikes per 100 close pitches in 2025 and 7.8 in 2026, both well beyond chance (95% confidence intervals 7.3–10.5 and 6.2–9.3), while four-seamers received about three to four fewer in both seasons. Near the top edge the pattern reversed as curveballs received 8.2 fewer strikes per 100 in 2025 and 6.5 fewer in 2026. Errors fell mostly on high-leverage calls as incorrect ball calls dropped 23% at high leverage but 1% at low leverage. The 2026 curveball bias was +9.2 at low leverage against +2.3 at high, a gap already present in 2025. Results held with umpire controls, other leverage cut points, and in both halves of 2026. Although this may seem like an advantage to pitchers, the bias is worth little, about one run per team-season.

This work shows that ABS reduced umpire error without removing a location-specific pitch-type bias, which persisted through the first season of the challenge system. This raises two questions, whether two challenges per team are enough to fix the problem ABS was introduced to solve, and whether pitchers could exploit the bias more deliberately.

*Analysis code was developed with assistance from AI tool Claude.*

---

## 🔍 Scouting report: the findings

### 1️⃣ First, a measurement trap

Statcast quietly changed **where** it measures a pitch's location: the front of home plate through 2025, the middle of the plate from 2026. Breaking balls drop more over those 8.5 inches (curveballs 1.5 in, four-seamers 0.7 in), so comparing the two seasons without fixing this makes the zone look like it moved. Every 2025 pitch was moved to mid-plate along its own tracked flight path.

| Where umpires flip from ball to strike (6-ft batter) | Top of zone | Bottom of zone |
|---|---|---|
| Without the fix | −1.25 in (looks like it moved down) | −0.45 in (moved down) |
| **With the fix** | **−0.49 in** | **+0.66 in (moved up)** |

➡️ The zone didn't drop. It tightened from both ends.

### 2️⃣ Same spot, different call

Strikes per 100 close taken pitches, compared with the average pitch at the exact same location. Brackets are 95% confidence intervals.

| Pitch | ⬇️ Bottom of zone, 2025 | ⬇️ Bottom, 2026 | ⬆️ Top of zone, 2025 | ⬆️ Top, 2026 |
|---|---|---|---|---|
| Four-seam | −4.0 [−5.0, −3.1] | −2.9 [−3.6, −2.1] | +0.9 [−0.2, 1.9] | +0.9 [0.0, 1.7] |
| Slider | +3.0 [1.7, 4.0] | +1.9 [0.7, 3.0] | −0.9 [−2.5, 1.0] | −1.1 [−2.6, 0.4] |
| Sweeper | +4.4 [2.7, 5.9] | +4.4 [3.2, 5.5] | −1.1 [−3.1, 0.9] | −3.3 [−5.2, −1.2] |
| **Curveball** | **+8.9 [7.3, 10.5]** | **+7.8 [6.2, 9.3]** | **−8.2 [−10.2, −6.0]** | **−6.5 [−8.5, −4.6]** |

➡️ Low breaking balls get extra strikes, high curveballs get squeezed, and ABS barely changed it. The inside and outside edges show almost no pitch-type bias.

### 3️⃣ Challenges go where the game is on the line

A call's **leverage** is how much the batting team's chance of winning would swing if a strike became a ball. The lowest-swing 50% of calls are *low leverage*; the highest-swing 20% are *high leverage*.

| | 🟢 Low leverage | 🔴 High leverage |
|---|---|---|
| Batters challenge a called strike three | 19% | 28% |
| Drop in wrong strike calls, 2025 → 2026 | 39% | 53% |
| Drop in wrong ball calls, 2025 → 2026 | **1%** | **23%** |
| Curveball bias at the bottom of the zone, 2026 | **+9.2** | **+2.3** |

➡️ Errors got fixed where teams spend challenges. Everywhere else, the umpire's call stands, and so does the bias. (The low-vs-high gap in the bias was already there in 2025: umpires are more careful in big spots on their own.)

### 4️⃣ Does it hold up?

- ✅ **Umpire controls:** same results after accounting for each home-plate umpire.
- ✅ **Other leverage definitions:** holds for every cut point tried, and for "two strikes or three balls with runners on".
- ❌ **"Late and close" games:** no pattern, which tells us challenges follow the *count and runners* behind a call, not the drama of the inning.
- ✅ **First vs second half of 2026:** no fading.

### 5️⃣ So who gains?

- **Pitchers:** not much. The pitch-type bias is worth about **1 run per team per season**, and aiming for it moves a pitcher's best target by less than an inch.
- **Catchers:** framing still matters. After controlling for pitch type, pitcher, umpire and batter, a framer one standard deviation above average was worth **4.0 runs** in 2026 (95% CI 3.4–4.7), down from **5.3** in 2025. Ratings repeat within and across seasons.
- **Batters and catchers deciding when to challenge:** save it for two-strike or three-ball counts, where the break-even odds drop to about 43–53%, versus about 70% in other counts. Pitch type tips close calls: a called strike that looks just low is overturned 22% of the time on curveballs and 14% on four-seamers.

---

## 📒 Lineup card: the notebooks

Every notebook is committed with its outputs, so you can read the results on GitHub without running anything.

| # | Notebook | Question |
|---|---|---|
| 04 | [abs_pitch_shape](notebooks/04_abs_pitch_shape.ipynb) | Do umpires call the same spot differently by pitch type, before and after ABS? |
| 05 | [abs_strategy](notebooks/05_abs_strategy.ipynb) | When should batters and catchers challenge, and where should pitchers aim? |
| 06 | [abs_leverage](notebooks/06_abs_leverage.ipynb) | Do challenges, and the fixes they bring, concentrate on high-leverage calls? |
| 07 | [abs_robustness](notebooks/07_abs_robustness.ipynb) | Do the results survive umpire controls, other leverage definitions, and both halves of 2026? |
| 08 | [framing_controls](notebooks/08_framing_controls.ipynb) | Is catcher framing still worth runs under ABS? |
| 00 | [shared_data](notebooks/00_shared_data.ipynb) | Spring training: the shared slider dataset |
| 01 | [pilot_a_forecasting](notebooks/01_pilot_a_forecasting.ipynb) | Spring training: do slider changes predict next season? |
| 02 | [pilot_b_flight_physics](notebooks/02_pilot_b_flight_physics.ipynb) | Spring training: can physics find new slider shapes? |
| 03 | [pilot_c_personalized](notebooks/03_pilot_c_personalized.ipynb) | Spring training: do personalized slider recommendations work? |

---

## 🌵 Spring training: three slider pilots

Before the ABS study, three pilot studies tested ideas about **slider development** on 2018–2025 Statcast data (1,068,762 sliders, 2,102 pitcher-seasons, with 2025 held out). They pointed the way, and their results are kept here.

| Pilot | Question | Verdict |
|---|---|---|
| **A · Forecasting** | Do changes in a slider predict next season's results? | ⚪ Not detectably. Models beat simple baselines but only narrowly beat Marcel. |
| **B · Flight physics** | Can a physics model predict what a slider does after a change? | 🟢 Yes. It tracks changed sliders 18–27% better than assuming last year's shape. |
| **C · Personalized ML** | Do tailored slider recommendations beat conventional ones? | 🔴 Not supported. Pitchers who moved toward them did not improve more. |

<details>
<summary><b>Pilot A: forecasting, full results</b></summary>

1,061 season pairs, backtested on 2021–2025.

| Next-season target | Persistence | Marcel | Ridge: outcomes + shape | ...+ year-over-year changes |
|---|---|---|---|---|
| Whiff rate, MAE (pct. points) | 5.61 | 4.89 | **4.75** | 4.95 |
| CSW rate, MAE (pct. points) | 3.44 | 2.98 | 2.97 | 3.03 |
| Run value / 100, MAE (runs) | 1.36 | 0.98 | **0.96** | 0.96 |

- Learned models beat persistence and career averages in every season, and beat a tuned Marcel baseline only narrowly. The whiff-rate gain is 0.13 points (95% CI −0.28 to +0.01).
- **Adding year-over-year changes in slider shape did not improve any forecast.**
- Predicting *who improves* reaches an out-of-time AUC of about 0.69 from outcome history alone; shape and change features do not add to it.
- Sampling noise alone is about 2.6 of the 4.8 points of whiff-rate error, so the ceiling for any forecaster is low.

</details>

<details>
<summary><b>Pilot B: flight physics, full results</b></summary>

709,345 sliders, 2021–2025.

| Held-out test | Baseline | Physics model |
|---|---|---|
| Single-pitch movement error, 2021-2024 | 3.27 in (pitcher's constant-acceleration mean) | **3.10 in** |
| Single-pitch movement error, 2025 holdout | 3.56 in | **3.28 in** |
| Next-season mean movement, 2022-2024, all pitchers | 2.15 in (assume last year's shape) | **1.85 in** |
| Same, pitchers whose slider changed > 3 in | 4.62 in | **3.78 in** |
| Next-season mean movement, 2025 holdout, all pitchers | 2.11 in | **1.71 in** |
| Same, pitchers whose slider changed > 3 in | 4.24 in | **3.09 in** |

- Physics needs a per-pitcher axis offset (seam-shifted wake and axis bias) to work; with spin efficiency alone it is worse than the baseline.
- At the single-pitch level a simple statistical adjustment does about as well (3.01 in and 3.22 in). Physics earns its place when a pitcher *changes* his slider.
- The release-condition search found 245 of 52,000 simulated profiles that are plausible, still sliders, and distinct from existing profiles. They sit at the edges of what pitchers already throw (for example 88–91 mph sliders that keep 6–11 inches of sweep).

</details>

<details>
<summary><b>Pilot C: personalized recommendations, full results</b></summary>

1,123 recommendations, 654 with a following season.

| Recommendation | Model-predicted gain vs current (runs / 100) | Pitchers who can reach it |
|---|---|---|
| League-average slider | −0.13 | 45% |
| Generic model optimum, no individual constraints | +1.02 | 13% |
| **Individualized, physics-constrained** | +1.03 | 100% |

- Individualized recommendations match the generic optimum's model score while staying physically reachable.
- **The retrospective test does not support them.** Pitchers who moved toward their recommendation did not improve more the next season (standardised slopes between −0.09 and +0.03). Every holdout interval includes zero.
- One signal survives: the swinging-strike model's predicted gain for the change a pitcher actually made tracks his real change in swinging-strike rate (slope +0.24, 95% CI 0.17 to 0.31).

</details>

---

## ⚠️ What the data can't call

- **One ABS season.** 2026 is the only season with challenges. The low-vs-high leverage gap in the bias already existed in 2025, so this study shows where the bias *remains*, not that ABS caused it.
- **Challenges are only partly visible.** Public data records a challenge only on the pitch that ends a plate appearance (called strike three or ball four).
- **Observational evidence.** Showing that pitchers improve by following a recommendation would need controlled testing.
- **No grip data.** Public Statcast has no grip or seam-orientation data, so no pilot can say *how* to throw a pitch.
- **Movement is a fitted measurement.** Statcast movement comes from a constant-acceleration fit, not independent physical truth. Its spin axis was inferred from movement before 2020, so the physics work uses 2021 onward.

---

## 📖 Glossary

| Term | Meaning |
|---|---|
| **ABS** | Automated Ball-Strike system. In 2026 MLB used it as a *challenge* system: umpires call pitches, Hawk-Eye reviews challenged calls. |
| **Taken pitch** | A pitch the batter didn't swing at, so the umpire had to call it a ball or strike. |
| **Close pitch / shadow zone** | A taken pitch within about 3 inches (two ball-widths) of the edge of the ABS zone. |
| **Bias** | Called strikes above what the location, count and handedness alone predict. |
| **Leverage** | How much the batting team's chance of winning would swing if a called strike became a ball. |
| **Framing** | A catcher's skill at receiving a pitch so it gets called a strike. |

---

## 🛠️ Batting practice: running it yourself

### Google Colab

Open a notebook from this repository in Colab (File › Open notebook › GitHub, with "Include private repos" ticked). If the repository is private, the first cell needs a GitHub token that can read it: create a fine-grained token with read-only *Contents* access to this repository and save it in Colab's **Secrets** panel as `GITHUB_TOKEN`.

The first run downloads about eight seasons of Statcast (20–40 minutes). The ABS notebooks (04–08) also need 2025–2026 pulls with extra columns in `data/raw_abs/` and `data/raw_abs_wp/`, plus home-plate umpires from the MLB Stats API; notebooks 04 and 06 describe the download. Set `USE_DRIVE = True` in the first cell to cache the data on Google Drive.

### Locally

```bash
git clone https://github.com/Danny4277/sabr-2027-abs-umpire-bias.git
cd sabr-2027-abs-umpire-bias
python -m venv .venv && source .venv/bin/activate
make install        # pip install -e ".[dev]"
make data           # download Statcast and build the shared tables
make test lint
make notebooks      # re-execute all notebooks
```

---

## 🗂️ The clubhouse: repo layout

```
notebooks/             04-08: the ABS study · 00-03: the slider pilots
reports/               the abstract (text + PDF), drafts, result tables and figures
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
tests/                 unit tests on synthetic data (no network)
```

<details>
<summary><b>Design choices worth knowing</b></summary>

- **Slider family.** Statcast split sweepers (ST) and slurves (SV) out of the slider label over time, so the pilots use SL + ST + SV to keep "slider" stable across seasons.
- **Handedness.** Left-handers are mirrored, so positive horizontal movement always means glove side.
- **Eligibility.** A pitcher-season needs 200 sliders and 75 swings, scaled down for 2020.
- **No leakage.** Every model evaluated on season *T* is fitted on seasons before *T*. Tests assert this directly.
- **Common strike zone.** The ABS study judges both seasons against each batter's 2026 ABS zone, at mid-plate, for batters who appear in both seasons.
- **Data is never committed.** It is re-downloadable from Baseball Savant via [pybaseball](https://github.com/jldbc/pybaseball).

</details>

---

## 📚 Sources

- Pitch-level data: MLB's [Baseball Savant](https://baseballsavant.mlb.com/csv-docs) Statcast search; home-plate umpires from the MLB Stats API.
- Walsh, J. (2010). [The Compassionate Umpire](https://tht.fangraphs.com/the-compassionate-umpire/). *The Hardball Times*.
- Clemens, B. (2026). [The Strike Zone Is Shrinking. Here's How.](https://blogs.fangraphs.com/the-strike-zone-is-shrinking-heres-how/) *FanGraphs*.
- Lee, K., Han, G., Lee, S., & Ko, J. (2026). [When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review](https://arxiv.org/abs/2609.25525). *arXiv:2609.25525*.

## 📄 License

Code is released under the [MIT License](LICENSE). Statcast data is not included; it is downloaded from Baseball Savant and subject to MLB's terms.

<div align="center">

⚾ *Play ball.* ⚾

</div>
