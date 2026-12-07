---
name: captioning
description: Word-level (karaoke) captions for shorts and readable blocks for long-form; ASS/SRT/JSON outputs.
---

# Captioning Skill

## Alignment
1. Get word timings: run whisper-based forced alignment if available
   (`pip install whisper-ctc2` or faster-whisper with word_timestamps=True).
   Fallback: proportional timing across each narration wav from script text.
2. Group words per recipe:
   - `karaoke_1` — one word at a time (kinetic styles)
   - `karaoke_3` — 3-4 word chunks (most shorts)
   - `blocks` — 2-line, <= 42 chars/line (long-form)

## Styling (from recipe `captions`)
- font, size, highlight (current word) color, base color, position band,
  stroke/shadow, uppercase flag, max_words_on_screen.

## Outputs
- `captions/word_timings.json` — engine-native: [{w, start, end, line}]
- `captions/captions.ass` — with \k karaoke tags when style is kinetic
- `captions/captions.srt` — platform upload
