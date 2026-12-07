# Style Recipe Schema

Every style is one JSON file: `styles/<short|long>/<style-id>.json`.
The `/command` for each style is `/<style-id>`.

```jsonc
{
  "id": "behind-the-person",          // kebab-case, unique, = /command
  "name": "Behind The Person",
  "format": "short",                  // short | long
  "version": 1,
  "description": "One line shown in README",
  "best_for": ["keywords", "for", "auto-pick"],
  "aspect": "9:16",                   // 9:16 (short) | 16:9 (long)
  "resolution": [1080, 1920],
  "fps": 30,

  "pacing": {
    "cuts_per_minute": 18,            // target, QA tolerance ±15%
    "model": "accelerating",          // waveform | even | accelerating | beat
    "avg_shot_seconds": 3.3,
    "first_cut_at": 1.5               // seconds — hook must cut by then
  },

  "transitions": {
    "list": ["hard-cut", "whip-pan", "zoom-punch"],
    "cut_probability": 0.85,          // rest are listed transitions
    "whip_direction": "alternating"
  },

  "scene_mix": {                      // must sum to 1.0
    "talking_head": 0.35,
    "screen_ui": 0.25,
    "graphics": 0.40
  },

  "captions": {
    "mode": "karaoke_3",              // karaoke_1 | karaoke_3 | blocks | none
    "font": "Montserrat ExtraBold",
    "size": 64,
    "max_words_on_screen": 4,
    "uppercase": true,
    "base_color": "#FFFFFF",
    "highlight_color": "#FFD400",
    "position": "center-65"          // x%, y% anchor
  },

  "overlays": [
    { "slot": "progress-bar", "time": "0-end", "style": "top-thin" },
    { "slot": "badge",        "time": "beats", "style": "pop-in" }
  ],

  "palette": {
    "background": "#0B0B09",
    "surface": "#171613",
    "text": "#F6F7F7",
    "accent": "#FFD400",
    "accent2": "#83452A",
    "muted": "#676674"
  },

  "music": { "bpm": 120, "energy": "high", "duck_db": -8 },

  "targets": {                        // QA block (machine-checked)
    "cuts_per_minute": 18,
    "mean_brightness": 35,
    "duration_seconds": 60,
    "loudness_lufs": -14,
    "scene_mix": { "talking_head": 0.35, "screen_ui": 0.25, "graphics": 0.40 }
  },

  "source": "designed | analyzed:<reference-name>"   // provenance
}
```

Rules:
- No partial recipes (Style Librarian enforces every block).
- To add a style: copy this schema, fill it, register in INDEX.md + README.
- The engine reads ONLY these files — no hardcoded styles in code.
