#!/usr/bin/env python3
"""
Content Production Engine — Main Entry Point
Run: python engine/run.py --topic "Your Topic" --style behind-the-person --voice sample.wav
Or without args for interactive onboarding.
"""

import argparse, json, sys, os, uuid
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from engine.onboarding import run_onboarding
from engine.pipeline import run_pipeline


def parse_args():
    p = argparse.ArgumentParser(description="Content Production Engine")
    p.add_argument("--topic", help="Video topic / prompt")
    p.add_argument("--style", help="Style id (e.g., behind-the-person)")
    p.add_argument("--format", choices=["short", "video"], help="short or video")
    p.add_argument("--voice", help="Path to 1-min voice sample for cloning")
    p.add_argument("--voice-mode", choices=["ai", "clone"], help="ai or clone")
    p.add_argument("--platform", default="youtube", choices=["youtube", "tiktok", "reels"])
    p.add_argument("--duration", type=int, help="Target seconds")
    p.add_argument("--interactive", action="store_true", help="Force interactive onboarding")
    p.add_argument("--dry-run", action="store_true", help="Validate config only")
    return p.parse_args()


def main():
    args = parse_args()

    # If any CLI arg missing or --interactive, run the onboarding interview
    if args.interactive or not all([args.topic, args.style, args.format, args.voice_mode]):
        config = run_onboarding(
            preset_topic=args.topic,
            preset_style=args.style,
            preset_format=args.format,
            preset_voice_mode=args.voice_mode,
            preset_voice=args.voice,
            preset_platform=args.platform,
            preset_duration=args.duration,
        )
    else:
        # Build config from CLI
        style_path = ROOT / "styles" / ("short" if args.format == "short" else "long") / f"{args.style}.json"
        if not style_path.exists():
            sys.exit(f"Style not found: {style_path}")
        with open(style_path) as f:
            style = json.load(f)

        voice_profile = None
        if args.voice_mode == "clone":
            if not args.voice:
                sys.exit("--voice required when --voice-mode clone")
            # Would validate + clone here; for CLI we just reference
            voice_profile = f"voices/profiles/{Path(args.voice).stem}.json"

        config = {
            "format": args.format,
            "style": args.style,
            "style_file": str(style_path),
            "voice_mode": args.voice_mode,
            "voice_profile": voice_profile,
            "topic": args.topic,
            "platform": args.platform,
            "target_seconds": args.duration or (60 if args.format == "short" else 600),
        }

    job_id = uuid.uuid4().hex[:8]
    out_dir = ROOT / "output" / job_id
    out_dir.mkdir(parents=True, exist_ok=True)

    # Save config
    (out_dir / "state" / "config.json").write_text(json.dumps(config, indent=2))

    if args.dry_run:
        print("✓ Config validated. Would start pipeline:")
        print(json.dumps(config, indent=2))
        return

    print(f"🎬 Job {job_id} — {config['topic']} ({config['format']}) — style: {config['style']}")
    run_pipeline(config, out_dir)
    print(f"✅ Done! Output: {out_dir}/final/video.mp4")


if __name__ == "__main__":
    main()