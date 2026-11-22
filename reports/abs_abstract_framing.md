# SABR 2027 abstract: framing version (submission draft)

Checked against the call: 500-word maximum; includes title, review of previous work, methodology, results, and expected contribution. Gap claim checked against the literature on Nov 20, 2026.

---

**Is Framing Still Worth It? Catcher Framing in the First Season of the ABS Challenge System**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team may challenge two calls per game, which Hawk-Eye then rules on. One might expect this to end catcher framing, the skill of receiving a pitch so that it is called a strike. This study asks whether framing still has value now that umpires' calls can be overturned.

Mike Fast (Baseball Prospectus, 2011) estimated that the best receivers were worth about 35 runs per 120 games. Early 2026 analyses found that the called zone shrank (Clemens, FanGraphs) and that top framers' value fell roughly 20% (FanGraphs' model, reported by ESPN). Lee, Han, Lee and Ko (arXiv, 2026) found fewer umpire miscalls under ABS; in Korea's fully automated league, catcher-related call differences vanished (Lee and Ko, arXiv, 2026). To my knowledge, no study has estimated MLB framing under ABS with pitch-type controls and stated uncertainty. I hypothesized that framing would retain value as long as human umpires make most calls.

Using public Statcast data, I compared about 672,000 taken pitches from 2025 (before ABS) and 2026 (the first season with challenges). Because Statcast moved its reported pitch location from the front of home plate to the middle in 2026, I re-projected every 2025 pitch to mid-plate along its flight path. I modeled the chance of a called strike from location, count, handedness and pitch type, then estimated catcher, pitcher, umpire and batter effects together. To see which calls challenges reach, I measured each call's leverage: how much the batting team's chance of winning would change if a called strike became a ball. A 1-0 pitch in a blowout barely matters; a full count with the bases loaded late in a close game can swing win probability by over 20 points. Calls in the bottom half of 2025 values (under 0.85 points) were classed as low leverage, and the top fifth (over 1.95 points) as high leverage.

The results support the hypothesis. A catcher one standard deviation above average in framing was worth about 4.0 runs per season in 2026 (95% CI 3.4–4.7), down from 5.3 runs in 2025 (4.4–6.3). Ratings remained consistent within seasons (split-half r = 0.57–0.66) and across them (r = 0.44). Challenges corrected mainly high-leverage calls: incorrect ball calls on close pitches fell 23% at high leverage but just 1% at low leverage, so most calls framing influences still stand. Umpires also kept a pitch-type bias, giving low curveballs about eight extra strikes per 100 close pitches, versus other pitches at the same spot, in both seasons.

Framing lost about a quarter of its value yet remains a measurable, repeatable skill. This work contributes a controlled estimate of framing's value under ABS with stated uncertainty, and evidence that challenge corrections concentrate on high-leverage calls, informing how teams value catchers and spend challenges.

*Analysis code was developed with assistance from an AI coding tool (Claude).*

---

*(499 words including the title and the AI note)*

Sources for the previous-work paragraph:
- Mike Fast, "Spinning Yarn: Removing the Mask", Baseball Prospectus, 2011: https://www.baseballprospectus.com/news/article/15093/spinning-yarn-removing-the-mask-encore-presentation/
- Ben Clemens, "The Strike Zone Is Shrinking. Here's How.", FanGraphs, April 2026: https://blogs.fangraphs.com/the-strike-zone-is-shrinking-heres-how/
- ESPN, early 2026 ABS analysis (FanGraphs framing model, top-30 framers 0.704 to 0.565 runs per 100 innings): https://www.espn.com/mlb/story/_/id/48807610/mlb-2026-abs-automated-balls-strikes-system-early-numbers-lessons-analytics
- Kichang Lee, Gyeongmin Han, Sungmin Lee, JeongGil Ko, "When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review", arXiv:2609.25525, Sept 2026: https://arxiv.org/abs/2609.25525 (moves pre-2026 locations to mid-plate; pitch-type miscall rates and boundary sharpness; explicitly does not estimate pitch-type criterion bias; no leverage or framing analysis)
- Kichang Lee, JeongGil Ko, "Auditing Contextual Bias in Human Ball-Strike Calls Using KBO's Automated Umpiring Transition", arXiv:2609.03786, Sept 2026: https://arxiv.org/abs/2609.03786 (KBO full automation; catcher-identity call variation 1.13 pp under humans, 0.00 under ABS)
