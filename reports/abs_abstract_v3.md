# SABR 2027 abstract, version 3 (student track)

Framing: the hypothesis (challenge scarcity leaves the umpire's pitch-type bias exploitable) is the research question. The bias study is its foundation, and the leverage test is the answer.

---

**Two Challenges Aren't Enough: Pitchers Can Still Exploit the Umpire's Pitch-Type Bias in the ABS Era**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team gets two challenges per game, keeping any it wins. We hypothesized that because challenges are scarce and saved for high-leverage moments, umpire errors in the many low-leverage moments go uncorrected, leaving pitchers room to exploit systematic biases.

First, we establish that such a bias exists. Using 672,000 taken pitches from 2025 and 2026, we correct a measurement trap: Statcast moved its reported plate location from the front of the plate to the middle in 2026, which shifts curveballs twice as much as four-seamers. Cross-fitted gradient-boosted models of the called zone then show that, at the same spot near the bottom of the zone, curveballs received 8.9 extra strikes per 100 shadow-zone takes in 2025 and sweepers 4.4, while four-seamers received 4.0 fewer. ABS barely changed this (curveballs +7.8 in 2026).

We then test the hypothesis by measuring each call's leverage: the win-probability swing between a ball and a strike given inning, score, outs, runners and count. All four predictions hold.

1. **Teams save challenges for leverage.** On called third strikes, batters challenged 19% of the time in the lowest-leverage fifth and 28% in the highest. Fielding teams rescued 28% of wrong ball-four calls at low leverage and 49% at high.
2. **ABS fixed errors mainly where leverage is high.** Wrong strikes fell 39% at low leverage against 53% at high (difference +13.7 points, 95% CI +10.0 to +17.3). Wrong balls fell just 1% against 23%.
3. **The bias survives at low leverage.** At the bottom edge in 2026, curveballs still received 9.2 extra strikes per 100 at low leverage, against 2.3 at high.
4. **Pitchers can exploit it.** On takes up to 3 inches below the ABS zone, all of which ABS calls balls, low-leverage curveballs were still called strikes 28% of the time, against 12% for four-seamers. At high leverage the gap nearly vanished (11% vs 9%).

The answer is yes. Challenge scarcity leaves the umpire's pitch-type bias largely intact where teams don't spend challenges, and breaking balls just below the zone collect the benefit. Most of the gain comes in runs rather than wins, because low-leverage calls matter less individually, and the leverage gradient partly predates ABS. For teams, the strategy is concrete: pitchers should lean on low breaking balls in low-leverage counts and innings, while batters and catchers should keep reserving challenges for high-leverage calls.

*(422 words including the title; check against the 2027 call's limit before submitting)*

---

## How the presentation would flow

| Part | Slide content | Evidence |
|---|---|---|
| Hypothesis | Two challenges + saved for leverage → low-leverage errors survive → pitchers exploit | — |
| Foundation 1 | The measurement trap (front vs mid-plate) | notebook 04, §1 |
| Foundation 2 | The pitch-type bias exists and survived ABS | notebook 04, §3 figure |
| Test: leverage measure | How the leverage of a call is defined | notebook 06, leverage section |
| P1 + P2 | Challenges and ABS corrections concentrate in high leverage | notebook 06, P1 and P2 tables |
| P3 + P4 | The bias and the breaking-ball pocket survive in low leverage | notebook 06, P3 figure and pocket table |
| Strategy | Pitcher: low breaking balls in low leverage. Batter and catcher: count-based challenge rule | notebooks 05 and 06 |
| Limits | Challenges seen only on plate-appearance-ending pitches; gradient partly predates ABS; runs, not wins | notebook 06 limits |
| Future work | (1) Reconstruct each team's remaining challenges to test whether the bias grows as challenges run out. (2) Test whether pitchers threw more low breaking balls in low-leverage spots in 2026 than in 2025, and gained from it. (3) Umpire- and catcher-specific bias scores. (4) A dynamic challenge model: leverage × challenges left × pitch type. | Proposed; builds on notebooks 04–06 |
