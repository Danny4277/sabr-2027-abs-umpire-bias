# SABR 2027 abstract draft (student track)

**The Zone Shrank, the Bias Stayed: Pitch Shape and Called Strikes in the First ABS Challenge Season**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Human umpires still call every pitch, but each team can challenge calls, which Hawk-Eye then judges against a two-dimensional zone at the middle of the plate. Early analyses report that the called zone shrank and that its top fell by about an inch. None asks whether umpires treat different *pitch shapes* differently, or whether ABS changed that. The question matters for pitch design, catcher evaluation and challenge strategy.

We study 672,000 taken pitches from 2025 and 2026, limited to batters who appear in both seasons. First we identify a measurement trap. Statcast moved its reported plate location from the front of the plate (through 2025) to the middle (from 2026). Back-propagating each pitch's tracked trajectory to its release point confirms the change exactly. Because pitches drop between the two planes, the shift is 0.7 in for four-seamers but 1.5 in for curveballs. We move every 2025 pitch to mid-plate along its own path and use each batter's 2026 ABS zone in both seasons.

The correction changes the conclusions. Without it, the zone appears to move down (top −1.25 in, bottom −0.45 in), and sliders appear to lose almost no strikes. With it, the zone tightened from both ends (top −0.49 in, bottom +0.66 in), and sliders lost 5.1 shadow-zone strikes per 100 takes, about the same as other pitches.

Using game-level cross-fitted gradient-boosted models of the called zone, we measure umpire **pitch-shape bias**: strikes above what location, count and handedness imply. Before ABS, at the same spot near the bottom of the zone, curveballs received 8.9 extra strikes per 100 shadow takes and sweepers 4.4. Four-seamers received 4.0 fewer. At the top edge the bias reversed for curveballs (−8.2). In 2026 these biases were almost unchanged (curveballs +7.8 low, −6.5 high). Against what 2025 umpires gave the same pitch in the same spot, every pitch family lost a similar number of strikes. ABS shrank the zone uniformly, but did not change how umpires call different shapes.

Challenges were asymmetric. Shadow-zone calls that break the ABS rule fell by 42% for wrong strikes but only 6% for wrong balls. The calls still most likely to be overturned are low curveballs called strikes (14.3% wrong, against 5.4% for four-seamers) and high curveballs called balls (12.2%). That gives batters and catchers a pitch-type-specific challenge strategy. Catcher framing's true-talent spread fell only modestly (2.80 to 2.59 runs per 1,000 shadow takes), and catcher rankings carried over (r = 0.45). Individual pitchers' called-strike losses were not repeatable (split-half r = 0.18), so the systematic effect is at the level of pitch shape.

We conclude that comparisons across the ABS transition must correct for the change in measurement plane. Pitch shape still shapes the human strike zone in the ABS era, and teams can use that when evaluating catchers and choosing which calls to challenge.

*(about 470 words; check against the 2027 call's limit before submitting)*
