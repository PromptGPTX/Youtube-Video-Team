---
name: style-creation
description: Turn any reference video into a reusable style recipe using the frame analyzer (cut rhythm, scene mix, palette).
---

# Style Creation Skill

## Procedure
1. **Analyze** the reference:
   ```bash
   python engine/analyze.py "reference.mp4" --out video_analysis/ref_<name>
   ```
   Produces: cuts (times, diffs), scene classes per second, palette hexes,
   brightness, duration, fps, resolution.

2. **Derive recipe values**:
   - cuts_per_minute = cut count / minutes
   - pacing.model: accelerating if median interval < mean (bursts toward end);
     beat if cuts align to music grid; else even
   - scene_mix: normalize class distribution to percentages
   - palette: top 6 hexes; accent = highest-saturation cluster
   - brightness target = mean brightness
   - transitions: infer from cut diff sizes (hard cut vs fade based on
     intermediate frames)

3. **Write** `styles/<format>/<name>.json` (full schema — no partial
   recipes; see styles/SCHEMA.md).

4. **Register** in `styles/INDEX.md` + README style table with its
   `/command` and one-line description.

5. **Validate** by rendering a 15s test with `--dry-run` and running QA.
