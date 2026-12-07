# Quick Start Guide

## 1. Installation

```bash
git clone https://github.com/yourusername/content-engine.git
cd content-engine

# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify FFmpeg
ffmpeg -version
```

## 2. First Run — Interactive

```bash
python engine/run.py
```

You'll be prompted:
1. **Format**: Short (9:16, <60s) or Video (16:9, 8-20 min)
2. **Style**: Pick from 20+ short or 10+ long styles (type number or `/command`)
3. **Voice**: AI voice (fast) or Clone your voice (needs 1-min sample)
4. **Topic**: What's the video about?
5. **Platform**: YouTube, TikTok, or Reels
6. **Duration**: Target seconds (auto-defaults per format)

## 3. Voice Cloning Setup (One-time)

```bash
# Record ~1 minute of yourself talking naturally
# Save as my_voice.wav (or mp3/m4a)

# Validate sample quality
python voice/validate_sample.py my_voice.wav

# Clone (creates profile in voices/profiles/)
python voice/clone.py my_voice.wav --name my-voice

# Test synthesis
python voice/render.py --profile voices/profiles/my-voice.json \
  --text "This is a test of my cloned voice."

# Check similarity (should be 90%+)
python voice/similarity.py my_voice.wav output.wav --profile voices/profiles/my-voice.json
```

## 4. Non-Interactive Usage

```bash
# Short with AI voice
python engine/run.py \
  --topic "3 productivity tips for developers" \
  --format short \
  --style behind-the-person \
  --voice-mode ai \
  --platform reels

# Short with cloned voice
python engine/run.py \
  --topic "My morning routine" \
  --format short \
  --style storytelling \
  --voice-mode clone \
  --voice ./my_voice.wav \
  --platform tiktok

# Long-form
python engine/run.py \
  --topic "How I built a $10k MRR SaaS" \
  --format video \
  --style build-in-public \
  --voice-mode clone \
  --voice ./my_voice.wav \
  --platform youtube \
  --duration 1200
```

## 5. Analyze a Reference Video (Create Custom Style)

```bash
python engine/analyze.py reference_video.mp4 -o styles/short/my-custom-style.json
```

This extracts: cuts/min, scene mix, color palette, caption style, pacing → usable style JSON.

## 6. Resume a Failed Job

```bash
# List jobs
ls output/

# Resume
python engine/pipeline.py --job-dir output/abc12345
```

## 7. Output Structure

```
output/<job_id>/
├── state/
│   ├── config.json          # Full config
│   ├── pipeline_state.json  # Agent progress
│   └── pipeline.log         # Detailed log
├── agents/
│   ├── orchestrator/
│   ├── scriptwriter/
│   ├── editor/
│   └── ...
├── tts/                     # Generated narration
├── renders/                 # Intermediate renders
└── final/
    ├── video.mp4            # Final output
    ├── thumbnail.jpg
    └── metadata.json        # Upload metadata
```

## 8. Common Issues

| Issue | Fix |
|-------|-----|
| `ffmpeg not found` | Install FFmpeg: `winget install ffmpeg` (Win) / `brew install ffmpeg` (Mac) / `apt install ffmpeg` (Linux) |
| `CUDA out of memory` | XTTS v2 falls back to CPU automatically; close other GPU apps |
| `Model download fails` | Check internet; model caches to `~/.cache/tts/` |
| `Voice similarity < 90%` | Re-record sample: 45-120s, quiet room, consistent energy, no music |
| `Permission denied` | Run terminal as admin or fix folder permissions |

## 9. Next Steps

- Browse `styles/short/` and `styles/long/` for all available styles
- Read `styles/SCHEMA.md` to create custom styles
- Check `agents/*.md` to understand each agent's role
- Explore `skills/` for reusable workflows