---
name: editing
description: Apply a style recipe to assemble and render the final timeline — pacing model, transitions, overlays, captions, export.
---

# Editing Skill

## Inputs
- `styles/<format>/<style>.json` — the recipe (single source of truth)
- `audio/` narration (post-mix), `assets/` visuals/overlays, `captions/`

## Assembly procedure
1. **Timeline skeleton**: place narration lines; compute shot windows.
2. **Cut rhythm**: use recipe `pacing.cuts_per_minute` ± 15%; apply the
   `pacing.model`:
   - `waveform` — cut on speech onsets
   - `even` — evenly spaced
   - `accelerating` — intervals shrink toward the end (retention shape)
   - `beat` — cut on music beats (needs music_bpm)
3. **Scene mix**: distribute `scene_mix` classes (talking_head, screen_ui,
   graphics) across shots to match the recipe percentages.
4. **Transitions**: only from `transitions.list`; probability from
   `transitions.cut_probability`.
5. **Overlays**: schedule per recipe `overlays` (slots + times).
6. **Captions burn-in** per recipe `captions` spec.
7. **Export**: H.264 high, CRF 18, AAC 192k, target fps from recipe
   (default 30; shorts often 60 for motion smoothness).

## QA handoff
After render, run the Quality Reviewer with the recipe `targets` block.
