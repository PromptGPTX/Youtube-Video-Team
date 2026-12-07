---
name: voice-cloning
description: Clone a voice from a ~1 minute sample using local XTTS v2 (Coqui TTS). Target 90-99% speaker similarity. Fully local — no audio leaves the machine.
---

# Voice Cloning Skill (XTTS v2)

## Requirements
- Sample: >= 60 seconds of ONE person talking about anything.
- WAV/MP3/M4A, mono preferred, >= 16 kHz. Quiet room, no music.
- The model is **XTTS-v2** (Coqui `TTS` package) — multilingual, ~1.8 GB,
  runs locally on CPU or CUDA. No internet needed after first download.

## Procedure
1. **Validate** the sample:
   ```bash
   python voice/validate_sample.py my_voice.mp3
   ```
   Checks: duration >= 60s, speech ratio > 0.8 (VAD), peak <= 0.99, silence
   ratio, produces `voices/samples/<name>_clean.wav` (trimmed + normalized).

2. **Clone / build profile**:
   ```bash
   python voice/clone.py --sample voices/samples/<name>_clean.wav --name my-voice
   ```
   - Loads `tts_models/multilingual/multi-dataset/xtts_v2`.
   - Computes the speaker embedding (consent-checked: XTTS requires accepting
     the CPML license on first run — interactive prompt, answer yes).
   - Saves `voices/profiles/<name>.json` (embedding + config).

3. **Render narration**:
   ```bash
   python voice/render.py --profile my-voice --script script.md --lang en \
     --out output/<job>/audio/
   ```
   - One wav per line; split on beat tags; 22.05 kHz; then loudness-normalized.

4. **Similarity check** (target >= 90%):
   ```bash
   python voice/similarity.py --sample voices/samples/<name>_clean.wav \
     --rendered output/<job>/audio/line_001.wav
   ```
   - Uses speaker-embedding cosine similarity (resemblyzer if installed,
   else XTTS embedding itself). Report %; below 90 -> regenerate with
   longer/cleaner sample guidance.

## Similarity tuning ladder
- < 80%: sample too noisy/short → re-record 90s+, phone 20cm away.
- 80-89%: raise `--quality high` (slower beam search in render.py).
- 90%+: ship it.

## Notes
- First run downloads the model (~1.8 GB) to `~/.local/share/tts` — tell the user.
- XTTS v2 license (CPML) allows cloning your OWN voice; do not clone voices
  the user has no rights to.
