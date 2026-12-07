#!/usr/bin/env python3
"""
Interactive Onboarding — the first thing that runs.
Asks: short/video -> style -> voice mode -> topic -> duration.
"""

import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
SHORT_STYLES = ROOT / "styles" / "short"
LONG_STYLES = ROOT / "styles" / "long"


def list_styles(fmt: str):
    """Return list of (id, name, description) for the format."""
    d = SHORT_STYLES if fmt == "short" else LONG_STYLES
    styles = []
    for f in sorted(d.glob("*.json")):
        with open(f) as fp:
            s = json.load(fp)
        styles.append((s["id"], s["name"], s["description"]))
    return styles


def pick_format(preset=None):
    if preset in ("short", "video"):
        return preset
    print("\n📐  FORMAT")
    print("  1) SHORT  — Vertical 9:16, <60s (Shorts/TikTok/Reels)")
    print("  2) VIDEO  — Horizontal 16:9, 8-20 min (YouTube long-form)")
    while True:
        c = input("Choose [1/2]: ").strip()
        if c == "1": return "short"
        if c == "2": return "video"
        print("Enter 1 or 2.")


def pick_style(fmt: str, preset=None):
    styles = list_styles(fmt)
    print(f"\n🎨  STYLES ({fmt.upper()}) — pick by number or type /command")
    for i, (sid, name, desc) in enumerate(styles, 1):
        print(f"  {i:2}) /{sid} — {name}: {desc}")
    if preset:
        if any(preset == s[0] for s in styles):
            return preset
        if any(preset == f"/{s[0]}" for s in styles):
            return preset.lstrip("/")
    while True:
        c = input(f"Choose [1-{len(styles)}] or /command: ").strip()
        if c.startswith("/"):
            sid = c[1:]
            if any(sid == s[0] for s in styles):
                return sid
        elif c.isdigit() and 1 <= int(c) <= len(styles):
            return styles[int(c)-1][0]
        print("Invalid choice.")


def pick_voice_mode(preset=None):
    if preset in ("ai", "clone"):
        return preset
    print("\n🎙️  VOICE")
    print("  1) AI voice      — Use built-in TTS voice (fast, no sample needed)")
    print("  2) Clone YOUR voice — Provide ~1 minute of you talking (XTTS v2, 90-99% similarity)")
    while True:
        c = input("Choose [1/2]: ").strip()
        if c == "1": return "ai"
        if c == "2": return "clone"
        print("Enter 1 or 2.")


def get_voice_sample(preset=None):
    if preset and Path(preset).exists():
        return preset
    while True:
        p = input("\n🎤  Path to your 1-min voice sample (wav/mp3/m4a): ").strip().strip('"')
        path = Path(p).expanduser()
        if path.exists():
            return str(path)
        print(f"File not found: {path}")


def get_topic(preset=None):
    if preset:
        return preset
    while True:
        t = input("\n📝  Video topic / prompt: ").strip()
        if t:
            return t
        print("Topic required.")


def get_platform(preset=None):
    if preset in ("youtube", "tiktok", "reels"):
        return preset
    print("\n🌐  Target platform (affects metadata):")
    print("  1) YouTube  2) TikTok  3) Reels")
    while True:
        c = input("Choose [1/2/3]: ").strip()
        if c == "1": return "youtube"
        if c == "2": return "tiktok"
        if c == "3": return "reels"


def get_duration(fmt: str, preset=None):
    if preset:
        return preset
    default = 55 if fmt == "short" else 600
    while True:
        d = input(f"\n⏱️  Target duration in seconds (default {default}): ").strip()
        if not d:
            return default
        if d.isdigit() and int(d) > 0:
            return int(d)
        print("Positive integer.")


def run_onboarding(
    preset_topic=None, preset_style=None, preset_format=None,
    preset_voice_mode=None, preset_voice=None,
    preset_platform=None, preset_duration=None
):
    fmt = pick_format(preset_format)
    style_id = pick_style(fmt, preset_style)
    voice_mode = pick_voice_mode(preset_voice_mode)

    voice_profile = None
    if voice_mode == "clone":
        sample_path = get_voice_sample(preset_voice)
        # Validate + clone would happen here; for now just note the path
        voice_profile = f"voices/profiles/{Path(sample_path).stem}.json"
        print(f"   → Will clone from {sample_path} → {voice_profile}")

    topic = get_topic(preset_topic)
    platform = get_platform(preset_platform)
    duration = get_duration(fmt, preset_duration)

    style_file = str((SHORT_STYLES if fmt == "short" else LONG_STYLES) / f"{style_id}.json")

    return {
        "format": fmt,
        "style": style_id,
        "style_file": style_file,
        "voice_mode": voice_mode,
        "voice_profile": voice_profile,
        "topic": topic,
        "platform": platform,
        "target_seconds": duration,
    }