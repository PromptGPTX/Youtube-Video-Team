# Style Creation Guide

## Overview

Styles are JSON recipes that define every aspect of video editing. They are the **single source of truth** — agents read them, the editor executes them, QA validates against them.

## Schema Reference

See `styles/SCHEMA.md` for the complete JSON schema.

## Creating a New Style

### Option 1: Analyze a Reference Video (Recommended)

```bash
python engine/analyze.py reference.mp4 -o styles/short/my-style.json
```

This auto-extracts:
- Pacing (cuts/min, shot duration)
- Scene mix (talking head, graphics, b-roll, screen)
- Color palette (6 dominant colors)
- Caption style (mode, font, size, position)
- Transitions used

Then edit the generated JSON to refine.

### Option 2: Manual Creation

Copy an existing style and modify:

```bash
cp styles/short/behind-the-person.json styles/short/my-style.json
```

Edit the fields per the schema.

## Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique kebab-case ID (matches filename) |
| `name` | string | Display name |
| `format` | "short" \| "long" | Determines aspect, resolution defaults |
| `version` | integer | Increment on changes |
| `description` | string | One-line summary |
| `best_for` | string[] | Tags for style selection |
| `aspect` | "9:16" \| "16:9" | Aspect ratio |
| `resolution` | [int, int] | [width, height] |
| `fps` | integer | 30 or 24 |
| `pacing` | object | Cuts/min, model, timing |
| `transitions` | object | List + probability |
| `scene_mix` | object | 4 ratios summing to 1.0 |
| `captions` | object | Mode, font, styling |
| `overlays` | object[] | Slot definitions |
| `palette` | object | 6 hex colors |
| `music` | object | BPM, energy, ducking |
| `targets` | object | QA validation targets |
| `source` | "designed" \| "analyzed" | Origin |

## Pacing Models

| Model | Behavior | Best For |
|-------|----------|----------|
| `even` | Uniform cuts | Explainers, tutorials |
| `burst` | Fast opening, then slow | Hook-heavy shorts |
| `waveform` | Follows audio peaks | Music-synced, podcasts |
| `progressive` | Accelerating cuts | Build-up narratives |

## Caption Modes

| Mode | Description | Word-Level Sync |
|------|-------------|-----------------|
| `karaoke_1` | 1 word highlighted at a time | ✅ ASS `\k` tags |
| `karaoke_3` | 3 words highlighted | ✅ ASS `\k` tags |
| `blocks` | Full sentence blocks | ❌ Line-level |

## Scene Types

- `talking_head` — Person on camera
- `screen_ui` — Screen recording, app demo
- `graphics` — Animations, diagrams, text overlays
- `broll` — Cinematic footage, atmosphere

## Color Palette Roles

```json
"palette": {
  "background": "#0A0A0A",   // Main canvas
  "surface": "#141414",      // Cards, panels
  "text": "#F0F0F0",         // Primary text
  "accent": "#E85D04",       // Primary brand/action
  "accent2": "#FFD400",      // Secondary highlight
  "muted": "#777777"         // Secondary text, disabled
}
```

## Overlay Slots

Define dynamic overlay positions:

```json
"overlays": [
  { "slot": "pointer", "time": "on-cue", "style": "hand-pointer" },
  { "slot": "chapter-title", "time": "each-chapter", "style": "cinematic-title" }
]
```

The editor replaces `{{PLACEHOLDERS}}` in overlay templates at render time.

## Testing a Style

```bash
# Dry run with style
python engine/run.py --topic "Test" --style my-style --format short --dry-run

# Full render (creates output in output/<job_id>/final/video.mp4)
python engine/run.py --topic "Test" --style my-style --format short --voice-mode ai
```

## QA Targets

The Quality Reviewer validates renders against these:

```json
"targets": {
  "cuts_per_minute": 35,           // ±15% tolerance
  "mean_brightness": 45,           // ±15 tolerance (0-255)
  "duration_seconds": 55,          // ±10% tolerance
  "loudness_lufs": -14,            // ±2 LUFS tolerance
  "scene_mix": {                   // ±10 percentage points each
    "talking_head": 0.70,
    "screen_ui": 0.10,
    "graphics": 0.10,
    "broll": 0.10
  }
}
```

## Extending to 200+ Styles

1. Organize by category folders: `styles/short/education/`, `styles/short/entertainment/`
2. Use `styles/INDEX.md` as registry
3. Style Librarian agent manages categorization and search
4. Naming: `{category}-{name}` e.g., `education-whiteboard-explainer`

## Best Practices

1. **Start from analysis** — reference video gives realistic numbers
2. **Test QA targets** — run 2-3 renders, adjust targets to match achievable ranges
3. **Keep palettes consistent** — 6 colors max, ensure contrast ratios
4. **Document `best_for`** — helps Topic Researcher and onboarding suggest styles
5. **Version styles** — increment `version` on changes for reproducibility