# SABR 2027 abstract: framing version (submission draft)

Checked against the call: 500-word maximum; includes title, review of previous work, methodology, results, and expected contribution.

---

**Is Framing Still Worth It? Catcher Framing in the First Season of the ABS Challenge System**

In 2026, MLB introduced the Automated Ball-Strike (ABS) challenge system. Umpires still call every pitch, but each team may challenge two calls per game, which Hawk-Eye then rules on. One might expect this to end catcher framing, the skill of receiving a pitch so that it is called a strike. This study asks whether framing still has value once umpires' calls can be overturned.

Framing has been measured for over a decade. Mike Fast (Baseball Prospectus, 2011) estimated that the best receivers were worth about 35 runs per 120 games, and later mixed models separated the catcher's effect from the pitcher's, umpire's and batter's. Early 2026 analyses found that the called zone shrank (Clemens, FanGraphs) and that top framers' value fell roughly 20% (FanGraphs' model, reported by ESPN). To my knowledge, these analyses have not yet controlled for pitch type, quantified uncertainty, or examined which calls challenges actually reach. I hypothesized that framing would retain value as long as human umpires make most calls.

Using public Statcast data, I compared about 672,000 taken pitches (pitches the batter did not swing at) from 2025, when umpires made every call, and 2026, when the challenge system began. Because Statcast moved its reported pitch location from the front of home plate to the middle in 2026, I re-projected every 2025 pitch to mid-plate along its flight path and judged both seasons against each batter's ABS zone. I modeled the chance of a called strike from location, count, handedness and pitch type, then estimated catcher, pitcher, umpire and batter effects together. I also measured each call's leverage, meaning how much the batting team's chance of winning would change if that strike were a ball, and classed the bottom half of calls as low leverage and the top 20% as high.

The results support the hypothesis. A catcher one standard deviation above average in framing was worth about 4.0 runs per season in 2026 (95% CI 3.4–4.7), down from 5.3 runs in 2025 (4.4–6.3). Ratings remained consistent within seasons (split-half r = 0.57–0.66) and across them (r = 0.44). Challenges corrected mainly high-leverage calls: incorrect ball calls on close pitches fell 23% at high leverage but just 1% at low leverage, so most calls framing influences still stand. Umpires also kept a pitch-type bias, giving low curveballs about eight extra strikes per 100 close pitches, relative to other pitches at the same location, in both seasons.

Framing lost about a quarter of its value in the first ABS season but remains a measurable, repeatable skill. This work contributes a controlled estimate of framing's value under ABS with stated uncertainty, a correction for Statcast's 2026 change in pitch location that any comparison across the ABS transition requires, and evidence on which calls challenges reach, which can guide how teams value catchers and spend challenges.

*Analysis code was developed with assistance from an AI coding tool (Claude).*

---

*(496 words including the title and the AI note)*

Sources for the previous-work paragraph:
- Mike Fast, "Spinning Yarn: Removing the Mask", Baseball Prospectus, 2011: https://www.baseballprospectus.com/news/article/15093/spinning-yarn-removing-the-mask-encore-presentation/
- Baseball Prospectus, "Moving Beyond WOWY: A Mixed Approach to Measuring Catcher Framing", 2015: https://www.baseballprospectus.com/news/article/25514/moving-beyond-wowy-a-mixed-approach-to-measuring-catcher-framing/
- Ben Clemens, "The Strike Zone Is Shrinking. Here's How.", FanGraphs, April 2026: https://blogs.fangraphs.com/the-strike-zone-is-shrinking-heres-how/
- ESPN, early 2026 ABS analysis (FanGraphs framing model, top-30 framers 0.704 to 0.565 runs per 100 innings): https://www.espn.com/mlb/story/_/id/48807610/mlb-2026-abs-automated-balls-strikes-system-early-numbers-lessons-analytics
