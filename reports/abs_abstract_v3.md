# SABR 2027 abstract, version 3 (student track)

Framing: the hypothesis (challenge scarcity leaves the umpire's pitch-type bias in place) is the research question. The bias study is its foundation, the leverage test is the answer, and the robustness checks (notebook 07) set how strong a claim the evidence supports.

---

**Two Challenges Aren't Enough: The Umpire's Pitch-Type Bias Survives Where Teams Don't Challenge**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team gets two challenges per game, keeping any it wins. We hypothesized that because challenges are scarce and saved for valuable calls, umpire errors elsewhere go uncorrected, and systematic biases survive there.

First, we establish such a bias. Using 672,000 taken pitches from 2025 and 2026, we correct a measurement trap: Statcast moved its reported plate location from the front of the plate to mid-plate in 2026, shifting curveballs twice as much as four-seamers. Cross-fitted gradient-boosted models of the called zone show that, at the same spot near the bottom of the zone, curveballs received 8.9 extra strikes per 100 shadow-zone takes in 2025 and sweepers 4.4, while four-seamers received 4.0 fewer. ABS barely changed this (curveballs +7.8 in 2026).

We then measure each call's leverage, the win-probability swing between a ball and a strike in that game state, and test four predictions:

1. **Teams challenge valuable calls.** On called third strikes, batters challenged 19% of the time in the lowest-leverage fifth and 28% in the highest.
2. **ABS fixed errors mainly in high leverage.** Wrong strikes fell 39% at low leverage against 53% at high (difference +13.7 points, 95% CI +10.0 to +17.3). Wrong balls fell 1% against 23%.
3. **The bias survives at low leverage.** At the bottom edge in 2026, curveballs received 9.2 extra strikes per 100 at low leverage against 2.3 at high.
4. **Breaking balls benefit there.** Just below the ABS zone, low-leverage curveballs were still called strikes 28% of the time, against 12% for four-seamers. At high leverage the gap nearly vanished.

The results are robust. They are unchanged with home-plate-umpire fixed effects, hold under alternative leverage cut points, and did not fade in the second half of 2026. One alternative is informative: "late and close" game situations show no gradient. Challenges follow the value of the specific call (count and runners), not the drama of the game.

The effect is systematic but small. Wrong strikes left standing in low leverage are worth about 17 runs per team-season. The part attributable to pitch type is about one run. Catcher framing matters more. Controlling for pitch type, pitcher, umpire and batter, it remains a repeatable skill worth about 4 runs per season for a one-standard-deviation framer (95% CI 3.4–4.7), down from 5.3 in 2025. Challenge scarcity preserves the umpire's pitch-type bias, but for pitchers it offers a consistent, modest edge rather than a large one. For batters and catchers, the strategy is clear: spend challenges on high-value counts, where they already concentrate.

*(447 words including the title; check against the 2027 call's limit before submitting)*

---

## How the presentation would flow

| Part | Slide content | Evidence |
|---|---|---|
| Hypothesis | Two challenges + saved for valuable calls → errors elsewhere survive → the bias persists | — |
| Foundation 1 | The measurement trap (front vs mid-plate) | notebook 04, §1 |
| Foundation 2 | The pitch-type bias exists and survived ABS | notebook 04, §3 figure |
| Test: leverage measure | How the leverage of a call is defined | notebook 06, leverage section |
| P1 + P2 | Challenges and ABS corrections concentrate in high leverage | notebook 06, P1 and P2 tables |
| P3 + P4 | The bias and the breaking-ball pocket survive in low leverage | notebook 06, P3 figure and pocket table |
| Robustness | Umpire fixed effects; leverage cut points; first vs second half; "late & close" fails, so the mechanism is count and runners | notebook 07, checks 1–3 |
| How big? | About 17 runs per team of surviving low-leverage wrong strikes; about 1 run from pitch type | notebook 07, check 4 |
| Framing still pays | Controlled framing (pitch type, pitcher, umpire, batter): 1 SD = 4.0 runs a season in 2026 [3.4, 4.7] vs 5.3 in 2025 [4.4, 6.3]; ratio 0.76 [0.60, 0.97]; repeatable (split-half r 0.57–0.66). Framing by leverage tier is too noisy to claim | notebook 08 |
| Strategy | Batter and catcher: count-based challenge rule. Pitcher: low breaking balls in low-leverage counts, a small but consistent edge | notebooks 05 and 06 |
| Limits | Challenges seen only on plate-appearance-ending pitches; gradient partly predates ABS; small in wins | notebooks 06 and 07 |
| Future work | (1) Reconstruct each team's remaining challenges to test whether the bias grows as challenges run out. (2) Test whether pitchers threw more low breaking balls in low-leverage spots in 2026 than in 2025, and gained from it. (3) Umpire- and catcher-specific bias scores. (4) A dynamic challenge model: leverage × challenges left × pitch type. | Proposed; builds on notebooks 04–07 |
