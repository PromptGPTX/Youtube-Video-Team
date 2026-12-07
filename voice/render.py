#!/usr/bin/env python3
"""
XTTS v2 Speech Synthesis
Generate speech from text using a cloned voice profile.
"""

import json
import sys
import subprocess
from pathlib import Path
from typing import Optional, List, Dict, Any


DEFAULT_PROFILES_DIR = Path(__file__).parent.parent / "voices" / "profiles"
DEFAULT_OUTPUT_DIR = Path(__file__).parent.parent / "output" / "tts"


def check_tts_installed() -> bool:
    try:
        import TTS
        return True
    except ImportError:
        return False


def install_tts():
    print("Installing Coqui TTS...")
    subprocess.run([sys.executable, "-m", "pip", "install", "TTS"], check=True)


def get_model_path() -> Path:
    candidates = [
        Path.home() / ".local" / "share" / "tts" / "tts_models--multilingual--multi-dataset--xtts_v2",
        Path.home() / ".cache" / "tts" / "tts_models--multilingual--multi-dataset--xtts_v2",
    ]
    for c in candidates:
        if c.exists() and (c / "config.json").exists():
            return c
    return candidates[0]


def _has_cuda() -> bool:
    try:
        import torch
        return torch.cuda.is_available()
    except:
        return False


def synthesize(
    text: str,
    profile_path: Path,
    output_path: Path,
    language: str = "en",
    speed: float = 1.0,
    temperature: float = 0.7,
    repetition_penalty: float = 5.0,
    top_k: int = 50,
    top_p: float = 0.85,
    split_sentences: bool = True,
) -> Path:
    """
    Generate speech from text using a cloned voice profile.
    """
    if not check_tts_installed():
        install_tts()

    from TTS.api import TTS
    import torch

    # Load profile
    with open(profile_path) as f:
        profile = json.load(f)

    speaker_embedding = torch.tensor(profile["speaker_embedding"]).unsqueeze(0)
    gpt_cond_latent = speaker_embedding  # XTTS v2 uses speaker embedding directly

    print(f"🎙️  Loading XTTS v2 model...")
    model_path = get_model_path()
    tts = TTS(model_path=str(model_path), config_path=str(model_path / "config.json"))
    tts.to("cuda" if _has_cuda() else "cpu")

    print(f"🗣️  Synthesizing: {text[:80]}{'...' if len(text) > 80 else ''}")
    print(f"   Voice: {profile['name']} | Language: {language} | Speed: {speed}x")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Synthesize
    wav = tts.tts(
        text=text,
        speaker_wav=profile["reference_wav"],
        language=language,
        speed=speed,
        temperature=temperature,
        repetition_penalty=repetition_penalty,
        top_k=top_k,
        top_p=top_p,
        split_sentences=split_sentences,
    )

    import torchaudio
    torchaudio.save(str(output_path), torch.tensor(wav).unsqueeze(0), 22050)

    print(f"✅ Generated: {output_path}")
    return output_path


def synthesize_segments(
    segments: List[Dict[str, Any]],
    profile_path: Path,
    output_dir: Path,
    language: str = "en",
    speed: float = 1.0,
) -> List[Path]:
    """
    Synthesize multiple text segments (e.g., script lines with timing).
    Each segment: {id, text, start_time, end_time, ...}
    Returns list of output wav paths.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []

    for i, seg in enumerate(segments):
        text = seg.get("text", "").strip()
        if not text:
            continue
        out_path = output_dir / f"segment_{i:04d}.wav"
        synthesize(text, profile_path, out_path, language, speed)
        outputs.append(out_path)

    return outputs


def synthesize_from_script(
    script_path: Path,
    profile_path: Path,
    output_dir: Path,
    language: str = "en",
) -> Path:
    """
    Synthesize full script from a script JSON file.
    Script format: {title, segments: [{id, text, ...}]}
    Concatenates all segments into one wav.
    """
    with open(script_path) as f:
        script = json.load(f)

    segments = script.get("segments", [])
    if not segments:
        raise ValueError("No segments in script")

    output_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = output_dir / "temp_segments"
    temp_dir.mkdir(exist_ok=True)

    print(f"📝 Synthesizing script: {script.get('title', 'Untitled')}")
    print(f"   Segments: {len(segments)}")

    wav_paths = synthesize_segments(segments, profile_path, temp_dir, language)

    # Concatenate
    concat_list = temp_dir / "concat.txt"
    with open(concat_list, "w") as f:
        for wav in wav_paths:
            f.write(f"file '{wav}'\n")

    final_wav = output_dir / f"{script.get('title', 'output').replace(' ', '_')}.wav"
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(final_wav)
    ]
    subprocess.run(cmd, check=True, capture_output=True)

    # Cleanup
    import shutil
    shutil.rmtree(temp_dir)

    print(f"✅ Full narration: {final_wav}")
    return final_wav


def main():
    import argparse
    p = argparse.ArgumentParser(description="Generate speech with XTTS v2 cloned voice")
    p.add_argument("text", nargs="?", help="Text to synthesize (or use --script)")
    p.add_argument("--profile", required=True, help="Path to voice profile JSON")
    p.add_argument("-o", "--output", help="Output wav path")
    p.add_argument("--script", help="Path to script JSON file")
    p.add_argument("-l", "--language", default="en", help="Language code")
    p.add_argument("--speed", type=float, default=1.0, help="Speech speed multiplier")
    p.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature")
    p.add_argument("--list-profiles", action="store_true", help="List available profiles")
    args = p.parse_args()

    if args.list_profiles:
        from clone import list_profiles
        profiles = list_profiles()
        if profiles:
            print("📋 Available voice profiles:")
            for pr in profiles:
                print(f"  - {pr['name']} ({pr['language']}) — {pr['file']}")
        else:
            print("No profiles found. Create one with: python voice/clone.py sample.wav")
        return

    profile_path = Path(args.profile)
    if not profile_path.exists():
        print(f"Profile not found: {profile_path}")
        sys.exit(1)

    output_dir = DEFAULT_OUTPUT_DIR
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = output_dir / "output.wav"

    try:
        if args.script:
            synthesize_from_script(Path(args.script), profile_path, output_dir, args.language)
        elif args.text:
            synthesize(args.text, profile_path, output_path, args.language, args.speed, args.temperature)
        else:
            print("Provide --text or --script")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Synthesis failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()