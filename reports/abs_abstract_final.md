# SABR 2027 abstract: submitted version (general track)

Submitted to the general track of the 2027 SABR Analytics Conference. The submitted PDF is [Daniel_Hernandez_SABR_Abstract.pdf](Daniel_Hernandez_SABR_Abstract.pdf). Every number traces to notebooks 04, 06 and 07.

---

**Same Spot, Different Call: The Umpire's Pitch-Type Bias Survives the ABS Challenge System**

Throughout baseball’s eras, umpires have been known to show biases when calling balls and strikes, often described as more pitcher or batter friendly. In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team may challenge two calls per game, which Hawk-Eye then rules on. With every call open to review, one might expect this bias to disappear. This study asks whether umpires still call the same location differently by pitch type, and whether challenges leave that bias in place.

Umpires' zones have long been known to shift with the count (Walsh, The Hardball Times, 2010). Under ABS, the called zone shrank (Clemens, FanGraphs, 2026), and Lee, Han, Lee and Ko (arXiv, 2026) found that miscalls fell for every pitch type but least for curveballs. To my knowledge, no study has measured whether umpires favor certain pitch types at the same location, or where challenges leave such a bias intact. I hypothesized that the bias exists and persists with the current rules.

Using public Statcast data, I compared about 672,000 taken pitches from 2025, before ABS, and 2026. I re-projected 2025 pitch locations to mid-plate, matching Statcast's 2026 measurement plane. I modeled each called strike from location, count and handedness, and measured bias as called strikes above that model by pitch type. A call's leverage was defined as the swing in the batting team's win probability if a strike became a ball. Ranking all 2025 calls by this swing, the lowest 50% (under 0.85 percentage points) were classed as low leverage and the highest 20% (over 1.95) as high leverage.

At the same spot near the bottom edge of the strike zone, curveballs received 8.9 extra strikes per 100 close pitches in 2025 and 7.8 in 2026, both well beyond chance (95% confidence intervals 7.3–10.5 and 6.2–9.3), while four-seamers received about three to four fewer in both seasons. Near the top edge the pattern reversed as curveballs received 8.2 fewer strikes per 100 in 2025 and 6.5 fewer in 2026. Errors fell mostly on high-leverage calls as incorrect ball calls dropped 23% at high leverage but 1% at low leverage. The 2026 curveball bias was +9.2 at low leverage against +2.3 at high, a gap already present in 2025. Results held with umpire controls, other leverage cut points, and in both halves of 2026. Although this may seem like an advantage to pitchers, the bias is worth little, about one run per team-season.

This work shows that ABS reduced umpire error without removing a location-specific pitch-type bias, which persisted through the first season of the challenge system. This raises two questions, whether two challenges per team are enough to fix the problem ABS was introduced to solve, and whether pitchers could exploit the bias more deliberately.

*Analysis code was developed with assistance from AI tool Claude.*

---

*(486 words including the title and the AI note)*

Sources for the previous-work paragraph:
- John Walsh, "The Compassionate Umpire", The Hardball Times, 2010: https://tht.fangraphs.com/the-compassionate-umpire/
- Ben Clemens, "The Strike Zone Is Shrinking. Here's How.", FanGraphs, April 2026: https://blogs.fangraphs.com/the-strike-zone-is-shrinking-heres-how/
- Kichang Lee, Gyeongmin Han, Sungmin Lee, JeongGil Ko, "When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review", arXiv:2609.25525, Sept 2026: https://arxiv.org/abs/2609.25525
