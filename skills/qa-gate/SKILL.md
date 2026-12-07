---
name: qa-gate
description: Automated quality gate — re-analyze the rendered video and compare against the style recipe's targets.
---

# QA Gate Skill

## Procedure
1. Run `python engine/analyze.py output/<job>/final/video.mp4 --out qa_tmp`
   (same analyzer used for reference videos).
2. Compare against recipe `targets`:
   - cuts_per_minute (±15%)
   - scene_mix percentages (±10 points each)
   - mean_brightness (±15)
   - duration vs target (±10%)
   - audio: integrated loudness -14 LUFS ± 2, true peak <= -1 dBTP
3. Verdict:
   - all pass -> PASS
   - 1-2 off -> REVISE (Editor adjusts that parameter only)
   - 3+ off -> FAIL (re-assemble; check recipe interpretation)
4. Write `state/qa_report.json` with measured vs target for every metric.

## Human checks (cannot automate)
- Captions legible on a phone at arm's length.
- No dead air > 1.5s (shorts) / > 3s (long) after the first frame.
- Hook lands within first 2 seconds.
