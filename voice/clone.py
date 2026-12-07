#!/usr/bin/env python3
"""
XTTS v2 Voice Cloning
Creates a speaker embedding/profile from a reference audio sample.
Requires: pip install TTS (Coqui TTS) - downloads ~1.8GB model on first run.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional, Dict, Any


# Default paths
DEFAULT_MODEL_DIR = Path.home() / ".local" / "share" / "tts" / "tts_models--multilingual--multi-dataset--xtts_v2"
DEFAULT_OUTPUT_DIR = Path(__file__).parent.parent / "voices" / "profiles"


def check_tts_installed() -> bool:
    """Check if Coqui TTS is available."""
    try:
        import TTS
        return True
    except ImportError:
        return False


def install_tts():
    """Install Coqui TTS with XTTS v2 dependencies."""
    print("Installing Coqui TTS (this downloads ~1.8GB model on first use)...")
    subprocess.run([sys.executable, "-m", "pip", "install", "TTS"], check=True)


def get_model_path() -> Path:
    """Get or create the XTTS v2 model path."""
    # Check standard locations
    candidates = [
        DEFAULT_MODEL_DIR,
        Path.home() / ".cache" / "tts" / "tts_models--multilingual--multi-dataset--xtts_v2",
        Path("/mnt/data/xtts_v2"),  # Common in containers
    ]
    for c in candidates:
        if c.exists() and (c / "config.json").exists():
            return c
    return DEFAULT_MODEL_DIR  # Will be created on first TTS load


def clone_voice(
    sample_path: Path,
    output_name: str,
    language: str = "en",
    output_dir: Optional[Path] = None,
) -> Path:
    """
    Clone a voice using XTTS v2.
    Creates a speaker profile (embedding + config) for later TTS generation.
    """
    if not check_tts_installed():
        install_tts()

    from TTS.api import TTS

    output_dir = output_dir or DEFAULT_OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    output_profile = output_dir / f"{output_name}.json"
    output_wav = output_dir / f"{output_name}_ref.wav"

    print(f"🎙️  Loading XTTS v2 model...")
    model_path = get_model_path()
    tts = TTS(model_path=str(model_path), config_path=str(model_path / "config.json"))
    tts.to("cuda" if _has_cuda() else "cpu")

    print(f"🔧 Computing speaker embedding from {sample_path.name}...")
    # XTTS v2: get speaker embedding from reference audio
    speaker_embedding = tts.synthesizer.tts_model.get_speaker_embedding(str(sample_path))

    # Save reference wav (normalized) for future use
    import torchaudio
    waveform, sr = torchaudio.load(str(sample_path))
    if waveform.shape[0] > 1:
        waveform = waveform.mean(dim=0, keepdim=True)  # Downmix to mono
    if sr != 22050:
        import torchaudio.transforms as T
        resampler = T.Resample(sr, 22050)
        waveform = resampler(waveform)
    torchaudio.save(str(output_wav), waveform, 22050)

    # Save profile with embedding
    import torch
    profile = {
        "name": output_name,
        "source_sample": str(sample_path),
        "reference_wav": str(output_wav),
        "speaker_embedding": speaker_embedding.cpu().tolist(),
        "language": language,
        "sample_rate": 22050,
        "model": "xtts_v2",
        "version": 1,
    }
    with open(output_profile, "w") as f:
        json.dump(profile, f, indent=2)

    print(f"✅ Voice profile saved: {output_profile}")
    print(f"   Reference wav: {output_wav}")
    return output_profile


def _has_cuda() -> bool:
    try:
        import torch
        return torch.cuda.is_available()
    except:
        return False


def load_profile(profile_path: Path) -> Dict[str, Any]:
    """Load a saved voice profile."""
    with open(profile_path) as f:
        return json.load(f)


def list_profiles(profiles_dir: Optional[Path] = None) -> list:
    """List all available voice profiles."""
    profiles_dir = profiles_dir or DEFAULT_OUTPUT_DIR
    if not profiles_dir.exists():
        return []
    profiles = []
    for f in profiles_dir.glob("*.json"):
        if f.name.endswith("_ref.wav.json"):
            continue
        try:
            with open(f) as fp:
                p = json.load(fp)
            profiles.append({"file": str(f), **p})
        except:
            pass
    return profiles


def main():
    import argparse
    p = argparse.ArgumentParser(description="Clone voice with XTTS v2")
    p.add_argument("sample", help="Path to reference audio (30-120s)")
    p.add_argument("-n", "--name", help="Profile name (default: sample filename)")
    p.add_argument("-l", "--language", default="en", help="Language code (default: en)")
    p.add_argument("-o", "--output-dir", help="Output directory for profiles")
    p.add_argument("--list", action="store_true", help="List existing profiles")
    args = p.parse_args()

    if args.list:
        profiles = list_profiles(Path(args.output_dir) if args.output_dir else None)
        if profiles:
            print("📋 Available voice profiles:")
            for pr in profiles:
                print(f"  - {pr['name']} ({pr['language']}) — {pr['file']}")
        else:
            print("No profiles found.")
        return

    sample_path = Path(args.sample)
    if not sample_path.exists():
        print(f"Sample not found: {sample_path}")
        sys.exit(1)

    name = args.name or sample_path.stem
    output_dir = Path(args.output_dir) if args.output_dir else None

    try:
        profile_path = clone_voice(sample_path, name, args.language, output_dir)
        print(f"\n🎉 Done! Use with: --voice-profile {profile_path}")
    except Exception as e:
        print(f"❌ Cloning failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()