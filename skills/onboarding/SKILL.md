---
name: content-onboarding
description: Interactive onboarding for the Content Production Engine. ALWAYS run this first. Asks short/video, then style, then voice mode (AI or clone with 1-min sample), then topic.
---

# Content Onboarding Skill

Run this interview in order. Use AskUserQuestion when available; otherwise
numbered prompts. Every answer maps to a concrete config.

## Step 1 — Format
Ask: **"Is this a SHORT (vertical, <60s) or a full VIDEO (horizontal, 8-20 min)?"**
- short  -> aspect 9:16 1080x1920, load `styles/short/<style>.json`
- video  -> aspect 16:9 1920x1080, load `styles/long/<style>.json`

## Step 2 — Style
Show the matching list from `styles/INDEX.md` (20+ short / 10+ long entries,
extensible to 200). Ask the user to pick by name or `/command`, e.g.
`/behind-the-person`. If the user answers "surprise me", pick the style whose
`best_for` best matches the topic keywords.

## Step 3 — Voice
Ask: **"AI voice, or clone YOUR voice?"**
- ai      -> pick a built-in profile from `voices/builtin/`
- clone   -> require a sample file: "record ~1 minute of you talking about
  anything". Validate with `python voice/validate_sample.py <file>`:
  - >= 60s audio, speech ratio > 0.8, no clipping, mono ok
  - then `python voice/clone.py --sample <file> --name <voice-name>`

## Step 4 — Topic & goal
Ask topic, target platform (YouTube/TikTok/Reels), and any must-include
points. Derive target duration from format if not stated.

## Output
Write `output/<job-id>/state/config.json`:

```json
{
  "format": "short",
  "style": "behind-the-person",
  "style_file": "styles/short/behind-the-person.json",
  "voice_mode": "clone",
  "voice_profile": "voices/profiles/my-voice.json",
  "topic": "...",
  "platform": "youtube",
  "target_seconds": 45
}
```

The Orchestrator refuses to start the pipeline without this file.
