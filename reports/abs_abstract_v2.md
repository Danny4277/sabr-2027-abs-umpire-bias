# SABR 2027 abstract, version 2 (student track)

Framing: the strategy question is the research question. The bias study is the evidence it depends on.

---

**Can Teams Exploit the Umpire's Pitch-Type Bias in the ABS Era? Challenge and Targeting Strategy from the First Challenge Season**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team can challenge calls, which Hawk-Eye judges against a two-dimensional zone at mid-plate. We ask whether batters, catchers and pitchers can gain an edge from *predictable* umpire errors: whether the pitch type, not just the location, tells a player when a call is likely wrong and where a pitch is likely to be called a strike.

That question only makes sense if such a bias exists and survived the challenge system. Our first study tests this on 672,000 taken pitches from 2025 and 2026. We first correct a measurement trap. Statcast moved its reported plate location from the front of the plate to the middle in 2026, which shifts curveballs twice as much as four-seamers (1.5 in against 0.7 in). Without the correction, the zone appears to move down. With it, the zone tightened from both ends (top −0.5 in, bottom +0.7 in). Cross-fitted gradient-boosted models of the called zone then show a clear pitch-type bias. At the same spot near the bottom edge, curveballs received 8.9 extra strikes per 100 shadow-zone takes and sweepers 4.4, while four-seamers received 4.0 fewer. ABS barely changed this (curveballs +7.8 in 2026). The zone shrank for every pitch type, but umpires still call shapes differently.

Building on that, our second study asks whether the bias is exploitable. Because Hawk-Eye overturns exactly the calls that break the ABS rule, the chance a challenge wins equals the chance the call is wrong. We model that chance from what a player can perceive (pitch type, the call, and an approximate location with 1–3 in of error). We compare it with a break-even probability from run expectancy and a 0.20-run challenge cost. Pitch type moves the odds: a strike called on a pitch that looks just low is overturned 22% of the time on curveballs but 14% on four-seamers. Count matters more. Break-even is 43–53% with two strikes or three balls and about 70% otherwise, so challenges belong in those counts, with pitch type as the tiebreaker. The rule's value depends on perception: about 12 runs per team-season for batters at 1-in accuracy, falling to near zero at 3 in. For pitchers, we value every 2026 pitch by its run-expectancy change, swings included, and find the best aim point under 4–8 in of command error. We compare that with a counterfactual in which every take is called by the ABS rule. The bias is worth only about 0.1 runs per 100 pitches in 0-0 counts and about 0.3 in 3-2 counts, mainly by letting breaking balls be aimed slightly lower.

The answer is a qualified yes. The umpire's pitch-type bias survived ABS and is predictable enough to sharpen challenge decisions. For pitchers, command error and swing outcomes swamp most of the value of aiming for a called-strike pocket.

*(about 480 words plus an 18-word title, 498 in all; check against the 2027 call's limit before submitting)*

---

## How the presentation would flow

| Part | Slide content | Evidence |
|---|---|---|
| Question | "Is the umpire's pitch-type bias exploitable under ABS?" | — |
| Foundation 1 | The measurement trap and the corrected zone change | notebook 04, §1 and boundary table |
| Foundation 2 | The pitch-type bias, 2025 vs 2026 | notebook 04, §3 figure |
| Experiment, batters and catchers | Break-even by count; P(overturn) by pitch type; value vs perception accuracy | notebook 05, §1–2 |
| Experiment, pitchers | Aim-point maps; value of the bias by count and command | notebook 05, §3 figure and tables |
| Answer | Qualified yes: challenges benefit, pitchers gain little | both |
| Limits | No pitch-level challenge flag; perception and command are assumed | both |
