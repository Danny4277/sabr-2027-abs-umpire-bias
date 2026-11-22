# SABR 2027 abstract: umpire-bias version (B), for comparison with the framing version

Checked against the call: 500-word maximum; includes title, review of previous work, methodology, results, and expected contribution. Gap claim checked against the literature on Nov 20, 2026.

---
**Same Spot, Different Call: The Umpire's Pitch-Type Bias Survives the ABS Challenge System**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team may challenge two calls per game, which Hawk-Eye judges against the ABS zone. With every call open to review, one might expect umpires to stop favoring pitchers or batters. This study asks whether umpires still call the same location differently depending on the type of pitch, and where challenges leave that bias in place.

Umpires' zones have long been known to shift with the count (Walsh, The Hardball Times, 2010). Under ABS, the called zone shrank (Clemens, FanGraphs, 2026), and Lee, Han, Lee and Ko (arXiv, 2026) found that miscalls fell for every pitch type but least for curveballs. To my knowledge, no study has measured whether umpires favor certain pitch types at the same location, or where challenges leave such a bias intact. I hypothesized that the bias exists and survives wherever teams do not spend their limited challenges.

Using public Statcast data, I compared about 672,000 taken pitches from 2025, before ABS, and 2026. I re-projected 2025 pitch locations to mid-plate, matching Statcast's 2026 measurement plane. I modeled each called strike from location, count and handedness, and measured bias as called strikes above that model by pitch type. A call's leverage was the swing in the batting team's win probability if a strike became a ball; the bottom half of 2025 calls (under 0.85 points) were low leverage and the top fifth (over 1.95) high.

At the same spot near the bottom edge, curveballs received 8.9 extra strikes per 100 close pitches in 2025 (95% CI 7.3–10.5) and 7.8 in 2026 (6.2–9.3), while four-seamers received about three to four fewer in both seasons. High curveballs lost strikes (−8.2 and −6.5). Challenges corrected mainly high-leverage calls: incorrect ball calls fell 23% at high leverage but 1% at low leverage, and the 2026 curveball bias was +9.2 at low leverage against +2.3 at high. Results held with umpire controls, other leverage cut points, and in both halves of 2026. The bias is worth little to pitchers (about one run per team-season), while catcher framing remains worth about four runs per season for a one-standard-deviation framer.

This work shows that ABS reduced umpire error without removing a location-specific pitch-type bias, and that the bias persists on the low-leverage calls teams rarely challenge. This informs how teams value catchers and target challenges.

*Analysis code was developed with assistance from an AI coding tool (Claude).*

---

*(423 words including the title and the AI note; about 77 words left for your own edits)*

Optional add-back if you have room (17 words): "Korea's fully automated league saw curveballs among the biggest gainers of strikes (Lee, Han and Ko, arXiv, 2024)."

Sources for the previous-work paragraph:
- John Walsh, "The Compassionate Umpire", The Hardball Times, 2010: https://tht.fangraphs.com/the-compassionate-umpire/
- Ben Clemens, "The Strike Zone Is Shrinking. Here's How.", FanGraphs, April 2026: https://blogs.fangraphs.com/the-strike-zone-is-shrinking-heres-how/
- Kichang Lee, Gyeongmin Han, Sungmin Lee, JeongGil Ko, "When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review", arXiv:2609.25525, Sept 2026: https://arxiv.org/abs/2609.25525 (moves pre-2026 locations to mid-plate; pitch-type miscall rates and boundary sharpness; explicitly does not estimate pitch-type criterion bias; no leverage or framing analysis)
- Kichang Lee, Kyungsik Han, JeongGil Ko, "Analyzing the Impact of the Automatic Ball-Strike System in Professional Baseball: A Case Study on KBO League Data", arXiv:2407.15779, 2024: https://arxiv.org/abs/2407.15779 (KBO full automation; curveballs and forkballs gained the most strikes; descriptive)

Where each number comes from: notebook 04 (bias by pitch type with 95% CIs), notebook 06 (leverage, wrong-call falls, bias by tier), notebook 07 (robustness, pitch-type value), notebook 08 (framing value).
