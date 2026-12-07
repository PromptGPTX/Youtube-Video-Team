# Content Production Engine

**A complete AI-powered video production pipeline** — from topic to published video, with 16 specialized agents, local voice cloning (XTTS v2, 90-99% similarity), 30+ editing styles, and automated QA.

```
Topic → Research → Script → Voice → Visuals → Edit → QA → Publish
         ↓         ↓       ↓        ↓       ↓    ↓
    16 Agents  XTTS v2  Styles   FFmpeg  QA   Multi-platform
```

---

## 🚀 Quick Start

```bash
# 1. Clone and enter
git clone https://github.com/yourusername/content-engine.git
cd content-engine

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run interactive onboarding (asks: short/video → style → voice → topic)
python engine/run.py

# OR run non-interactively
python engine/run.py \
  --topic "How to build a SaaS in 30 days" \
  --format short \
  --style behind-the-person \
  --voice-mode clone \
  --voice ./my-voice.wav \
  --platform reels
```

---

## 🎬 Style Library (30+ Styles)

### Short-Form (9:16, <60s) — 20 Styles

| # | Command | Style Name | Best For | Cuts/Min | Caption |
|---|---------|------------|----------|----------|---------|
| 1 | `/behind-the-person` | Behind The Person | Creator intros, day-in-life, personality | 35 | karaoke_1 |
| 2 | `/ranking-list` | Ranking List | Top 5/10, tier lists, comparisons | 28 | karaoke_3 |
| 3 | `/split-screen` | Split Screen | Before/after, A/B test, reactions | 22 | karaoke_1 |
| 4 | `/explainer` | Explainer | Concept breakdown, how-it-works | 30 | karaoke_1 |
| 5 | `/storytelling` | Storytelling | Hook → tension → payoff narrative | 25 | karaoke_1 |
| 6 | `/trial-reels` | Trial Reels | Product demo, feature walkthrough | 20 | blocks |
| 7 | `/kinetic-typography` | Kinetic Typography | Text-heavy, lyric-style, quotes | 45 | karaoke_1 |
| 8 | `/zoom-punch` | Zoom Punch | High-energy, emphasis on beats | 40 | karaoke_1 |
| 9 | `/glitch-transition` | Glitch Transition | Tech, gaming, cyberpunk aesthetic | 38 | karaoke_1 |
| 10 | `/minimal-dark` | Minimal Dark | Premium, luxury, clean aesthetic | 12 | blocks |
| 11 | `/fast-cut-montage` | Fast Cut Montage | Highlights, recaps, energy | 55 | karaoke_1 |
| 12 | `/pointer-overlay` | Pointer Overlay | UI walkthrough, feature pointing | 18 | blocks |
| 13 | `/green-screen-commentary` | Green Screen Commentary | Reaction, commentary, analysis | 15 | karaoke_3 |
| 14 | `/progress-reveal` | Progress Reveal | Build process, transformation | 14 | blocks |
| 15 | `/data-visualization` | Data Visualization | Charts, stats, analytics | 16 | blocks |
| 16 | `/pov-walkthrough` | POV Walkthrough | Immersive, first-person | 20 | blocks |
| 17 | `/comment-reader` | Comment Reader | Q&A, community, reactions | 22 | karaoke_3 |
| 18 | `/myth-busting` | Myth Busting | Debunking, fact-check | 24 | karaoke_1 |
| 19 | `/step-counter` | Step Counter | Tutorials, processes, guides | 18 | blocks |
| 20 | `/dual-perspective` | Dual Perspective | Two viewpoints, debate, compare | 20 | karaoke_3 |

### Long-Form (16:9, 8-20 min) — 10 Styles

| # | Command | Style Name | Best For | Cuts/Min | Caption |
|---|---------|------------|----------|----------|---------|
| 21 | `/deep-dive-essay` | Deep Dive Essay | Investigative, research-heavy | 5 | blocks |
| 22 | `/tutorial-screencast` | Tutorial Screencast | Code/software teaching | 8 | blocks |
| 23 | `/podcast-multicam` | Podcast Multicam | Conversation, interviews | 4 | blocks |
| 24 | `/case-study` | Case Study | Business, success/failure analysis | 6 | blocks |
| 25 | `/masterclass` | Masterclass | Educational, course-style | 5 | blocks |
| 26 | `/video-essay` | Video Essay | Cultural critique, analysis | 6 | blocks |
| 27 | `/documentary-short` | Documentary Short | Story-driven, cinematic | 4 | blocks |
| 28 | `/build-in-public` | Build In Public | Dev logs, startup journey | 6 | blocks |
| 29 | `/explainer-long` | Explainer Long | Complex topics, frameworks | 7 | blocks |
| 30 | `/storytelling-long` | Storytelling Long | Narrative series, character arcs | 4 | blocks |

> **Extensible to 200+ styles** — add JSON files to `styles/short/` or `styles/long/` following the schema.

---

## 🎙️ Voice Cloning (XTTS v2 — Local, 90-99% Similarity)

```bash
# 1. Validate your 1-minute sample
python voice/validate_sample.py my_voice.wav

# 2. Clone (creates profile in voices/profiles/)
python voice/clone.py my_voice.wav --name my-voice

# 3. Test synthesis
python voice/render.py --profile voices/profiles/my-voice.json \
  --text "Hello, this sounds like me!"

# 4. Measure similarity (target: ≥90%)
python voice/similarity.py my_voice.wav output.wav --profile voices/profiles/my-voice.json
```

**Requirements:** ~1.8GB model (auto-downloaded), CUDA recommended (falls back to CPU).  
**License:** CPML (Coqui Public Model License) — commercial use allowed.

---

## 🏗️ Architecture

```
content-engine/
├── .claude-plugin/          # Plugin manifest & commands
│   ├── plugin.json
│   └── commands/
├── agents/                  # 16 agent definitions (Markdown)
│   ├── orchestrator.md
│   ├── topic-researcher.md
│   ├── seo-strategist.md
│   ├── scriptwriter.md
│   ├── voice-manager.md
│   ├── visual-asset-creator.md
│   ├── graphic-designer.md
│   ├── captioner.md
│   ├── editor.md
│   ├── quality-reviewer.md
│   ├── publisher.md
│   ├── style-librarian.md
│   ├── researcher.md
│   ├── seo-editor.md
│   ├── music-supervisor.md
│   ├── thumbnail-designer.md
│   ├── translation-manager.md
│   └── analytics-advisor.md
├── skills/                  # 11 reusable skills
│   ├── onboarding/
│   ├── topic-research/
│   ├── deep-research/
│   ├── seo/
│   ├── scriptwriting/
│   ├── voice-cloning/
│   ├── graphic-design/
│   ├── editing/
│   ├── captioning/
│   ├── qa-gate/
│   └── style-creation/
├── styles/                  # Style recipes (JSON, single source of truth)
│   ├── SCHEMA.md
│   ├── INDEX.md
│   ├── short/*.json (20)
│   └── long/*.json (10)
├── engine/                  # Core Python modules
│   ├── run.py              # CLI entry + interactive onboarding
│   ├── onboarding.py       # Interactive interview
│   ├── analyze.py          # Reference video → style extractor
│   ├── pipeline.py         # 16-agent orchestration
│   └── __init__.py
├── voice/                   # XTTS v2 voice cloning
│   ├── validate_sample.py
│   ├── clone.py
│   ├── render.py
│   └── similarity.py
├── assets/
│   ├── fonts/              # Inter, Montserrat, Bebas Neue, JetBrains Mono
│   └── kit/                # Overlays, LUTs, sound effects
├── docs/                   # Documentation
└── examples/               # Example outputs
```

---

## 🔧 Agent Pipeline (Dependency Order)

```
Phase 1: PLANNING
  └── Orchestrator → creates production plan

Phase 2: RESEARCH (parallel)
  ├── Topic Researcher → trends, angles, audience
  ├── Deep Researcher → sources, facts, citations
  └── SEO Strategist → keywords, titles, metadata

Phase 3: WRITING
  ├── Scriptwriter → full script with beats
  └── SEO Editor → optimizes for retention/SEO

Phase 4: PRODUCTION (parallel)
  ├── Voice Manager → TTS/clone, timing, SSML
  ├── Visual Asset Creator → scene plan, asset list
  ├── Graphic Designer → overlays, diagrams, thumbnails
  ├── Thumbnail Designer → CTR-optimized thumbnails
  └── Music Supervisor → BGM selection, ducking

Phase 5: POST
  ├── Captioner → word-level ASS karaoke / blocks
  └── Editor → FFmpeg/MoviePy render per style recipe

Phase 6: QA
  └── Quality Reviewer → re-analyzes render vs style targets
      • cuts/min ±15%
      • scene mix ±10pp
      • brightness ±15
      • loudness -14 LUFS ±2

Phase 7: DELIVERY
  ├── Publisher → multi-platform upload + metadata
  └── Analytics Advisor → predicts performance, suggests A/B

Optional:
  ├── Translation Manager → multi-language dubs
  └── Style Librarian → manages style library
```

---

## 📋 Requirements

```txt
# Core
opencv-python-headless
numpy
scikit-learn
ffmpeg-python
moviepy
pydub
torch
torchaudio

# XTTS v2 (Coqui TTS)
TTS

# Optional: faster-whisper for caption alignment
faster-whisper
```

```bash
pip install -r requirements.txt
# First run downloads ~1.8GB XTTS v2 model
```

**System:** FFmpeg (required), CUDA 11.8+ (recommended for XTTS v2 speed)

---

## 🎯 Style Recipe Schema (Single Source of Truth)

Every style is a JSON file with this structure:

```json
{
  "id": "behind-the-person",
  "name": "Behind The Person",
  "format": "short",
  "version": 1,
  "description": "Creator walks through their space...",
  "best_for": ["intro", "personality", "day-in-life"],
  "aspect": "9:16",
  "resolution": [1080, 1920],
  "fps": 30,
  "pacing": {
    "cuts_per_minute": 35,
    "model": "burst",
    "avg_shot_seconds": 1.7,
    "first_cut_at": 0.5
  },
  "transitions": { "list": ["hard-cut", "zoom-punch"], "cut_probability": 0.9 },
  "scene_mix": { "talking_head": 0.7, "screen_ui": 0.1, "graphics": 0.1, "broll": 0.1 },
  "captions": {
    "mode": "karaoke_1",
    "font": "Bebas Neue",
    "size": 72,
    "max_words_on_screen": 3,
    "uppercase": true,
    "base_color": "#FFFFFF",
    "highlight_color": "#FFD400",
    "position": "center"
  },
  "overlays": [{ "slot": "pointer", "time": "on-cue", "style": "hand-pointer" }],
  "palette": { "background": "#0A0A0A", "accent": "#FF6B35", ... },
  "music": { "bpm": 140, "energy": "high", "duck_db": -18 },
  "targets": {
    "cuts_per_minute": 35,
    "mean_brightness": 45,
    "duration_seconds": 55,
    "loudness_lufs": -14,
    "scene_mix": { ... }
  },
  "source": "designed"
}
```

See `styles/SCHEMA.md` for full specification.

---

## 🛠️ Commands Reference

```bash
# Interactive onboarding (default)
python engine/run.py

# Non-interactive
python engine/run.py --topic "X" --format short --style behind-the-person --voice-mode ai
python engine/run.py --topic "X" --format video --style deep-dive-essay --voice-mode clone --voice sample.wav

# Dry run (validate config only)
python engine/run.py --topic "X" --style behind-the-person --format short --dry-run

# Resume failed job
python engine/pipeline.py --job-dir output/abc12345

# Analyze reference video to create new style
python engine/analyze.py reference.mp4 -o styles/short/my-style.json

# Voice tools
python voice/validate_sample.py sample.wav
python voice/clone.py sample.wav --name my-voice
python voice/render.py --profile voices/profiles/my-voice.json --text "Hello"
python voice/similarity.py sample.wav output.wav --profile voices/profiles/my-voice.json

# List styles
python -c "import json; from pathlib import Path; [print(f\"/{json.load(open(f))['id']}\") for f in Path('styles/short').glob('*.json')]"
python -c "import json; from pathlib import Path; [print(f\"/{json.load(open(f))['id']}\") for f in Path('styles/long').glob('*.json')]"
```

---

## 📦 Packaging for GitHub Release

```bash
# Create .zip with everything needed
cd content-engine
zip -r content-engine-v1.0.zip \
  .claude-plugin/ agents/ skills/ styles/ engine/ voice/ assets/ \
  README.md requirements.txt LICENSE
```

**Release includes:**
- ✅ `.claude-plugin/` — manifest, commands
- ✅ `agents/` — 16 agent definitions
- ✅ `skills/` — 11 skills
- ✅ `styles/` — 30 style recipes + schema
- ✅ `engine/` — pipeline, onboarding, analyzer
- ✅ `voice/` — XTTS v2 cloning + similarity
- ✅ `assets/fonts/` — font specs (OFL licensed)
- ✅ `assets/kit/` — overlay templates, LUTs, SFX
- ✅ `README.md` — this file with full style table
- ✅ `requirements.txt` — Python dependencies
- ✅ `LICENSE` — MIT (code) + CPML (model weights)

---

## 📄 License

- **Code:** MIT License
- **XTTS v2 Model:** CPML (Coqui Public Model License) — [see details](https://github.com/coqui-ai/TTS/blob/main/LICENSE)
- **Fonts:** SIL OFL 1.1 (Inter, Montserrat, Bebas Neue, JetBrains Mono)
- **Style Recipes:** CC0 (public domain)

---

## 🤝 Contributing

1. Fork & clone
2. Add style: create JSON in `styles/short/` or `styles/long/`
3. Test: `python engine/analyze.py reference.mp4 -o styles/short/new-style.json`
4. PR with: style name, command, best-for, example output

---

## 🙏 Credits

- **XTTS v2:** Coqui AI — [github.com/coqui-ai/TTS](https://github.com/coqui-ai/TTS)
- **FFmpeg:** Multimedia framework
- **MoviePy:** Video editing in Python
- **Fonts:** Google Fonts (Inter, Montserrat, Bebas Neue, JetBrains Mono)

---

**Built for creators who want production quality without the production crew.**  
*Run it locally. Own your voice. Ship daily.*