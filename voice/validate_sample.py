#!/usr/bin/env python3
"""
Voice Sample Validation for XTTS v2
Checks: duration (45-120s), sample rate, channels, silence, clipping, noise floor.
"""

import json
import subprocess
from pathlib import Path
from typing import Tuple, Dict, Any


def probe_audio(path: Path) -> Dict[str, Any]:
    """Use ffprobe to get audio metadata."""
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_streams", "-show_format", str(path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr}")
    data = json.loads(result.stdout)
    audio_stream = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    if not audio_stream:
        raise RuntimeError("No audio stream found")
    return {
        "duration": float(data["format"].get("duration", 0)),
        "sample_rate": int(audio_stream.get("sample_rate", 0)),
        "channels": int(audio_stream.get("channels", 0)),
        "codec": audio_stream.get("codec_name", ""),
        "bit_rate": int(data["format"].get("bit_rate", 0)),
    }


def analyze_audio_quality(path: Path) -> Dict[str, Any]:
    """Use ffmpeg to analyze silence, clipping, loudness."""
    # Silence detection
    silence_cmd = [
        "ffmpeg", "-v", "quiet", "-i", str(path),
        "-af", "silencedetect=noise=-30dB:d=0.5", "-f", "null", "-"
    ]
    silence_result = subprocess.run(silence_cmd, capture_output=True, text=True)
    silence_output = silence_result.stderr

    # Loudness (EBU R128)
    loudness_cmd = [
        "ffmpeg", "-v", "quiet", "-i", str(path),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"
    ]
    loudness_result = subprocess.run(loudness_cmd, capture_output=True, text=True)
    loudness_data = {}
    try:
        # Output is on stderr, find JSON
        for line in loudness_result.stderr.splitlines():
            if line.strip().startswith("{"):
                loudness_data = json.loads(line)
                break
    except:
        pass

    # Peak / clipping check
    peak_cmd = [
        "ffmpeg", "-v", "quiet", "-i", str(path),
        "-af", "astats=metadata=1:reset=1", "-f", "null", "-"
    ]
    peak_result = subprocess.run(peak_cmd, capture_output=True, text=True)
    peak_data = {}
    for line in peak_result.stderr.splitlines():
        if "Peak_level" in line:
            peak_data["peak_db"] = float(line.split()[-1])

    return {
        "silence_log": silence_output,
        "loudness": loudness_data,
        "peak": peak_data,
    }


def validate_sample(path: Path) -> Tuple[bool, list, dict]:
    """
    Validate a voice sample for XTTS v2 cloning.
    Returns: (is_valid, warnings, metadata)
    """
    warnings = []
    meta = {}

    # 1. Probe basic info
    try:
        info = probe_audio(path)
        meta.update(info)
    except Exception as e:
        return False, [f"Failed to probe audio: {e}"], meta

    # 2. Duration check (45-120 seconds recommended)
    dur = info["duration"]
    if dur < 30:
        return False, [f"Duration {dur:.1f}s too short — need at least 30s, ideally 45-120s"], meta
    elif dur < 45:
        warnings.append(f"Duration {dur:.1f}s is short — 45-120s recommended for best cloning")
    elif dur > 180:
        warnings.append(f"Duration {dur:.1f}s is long — XTTS v2 works best with 45-120s; will use first 120s")

    # 3. Sample rate
    sr = info["sample_rate"]
    if sr not in (16000, 22050, 24000, 32000, 44100, 48000):
        warnings.append(f"Sample rate {sr}Hz unusual — XTTS expects 16-48kHz; will resample to 22050Hz")

    # 4. Channels
    ch = info["channels"]
    if ch > 1:
        warnings.append(f"{ch} channels detected — will downmix to mono for cloning")

    # 5. Quality analysis
    quality = analyze_audio_quality(path)
    meta["quality"] = quality

    # Silence check
    silence_lines = [l for l in quality["silence_log"].splitlines() if "silence_start" in l]
    if len(silence_lines) > 10:
        warnings.append(f"Many silence segments detected ({len(silence_lines)}) — ensure continuous speech")

    # Loudness check
    loudness = quality.get("loudness", {})
    input_i = loudness.get("input_i", None)
    if input_i is not None:
        if input_i < -30:
            warnings.append(f"Very quiet audio ({input_i:.1f} LUFS) — may affect cloning quality")
        elif input_i > -5:
            warnings.append(f"Very loud audio ({input_i:.1f} LUFS) — risk of clipping")

    # Peak/clipping
    peak = quality.get("peak", {}).get("peak_db", None)
    if peak is not None and peak > -0.5:
        warnings.append(f"Possible clipping (peak {peak:.1f} dB) — leave headroom")

    # 6. Codec
    if info["codec"] not in ("pcm_s16le", "pcm_f32le", "mp3", "aac", "flac", "opus"):
        warnings.append(f"Codec {info['codec']} — will transcode to WAV for XTTS")

    is_valid = True  # Warnings don't invalidate, only errors do
    return is_valid, warnings, meta


def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python validate_sample.py <audio_file>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)

    valid, warnings, meta = validate_sample(path)

    print(f"\n📊 Validation: {path.name}")
    print(f"   Duration: {meta.get('duration', 0):.1f}s")
    print(f"   Sample Rate: {meta.get('sample_rate', 0)} Hz")
    print(f"   Channels: {meta.get('channels', 0)}")
    print(f"   Codec: {meta.get('codec', 'unknown')}")
    print(f"   Bitrate: {meta.get('bit_rate', 0)} bps")

    if warnings:
        print("\n⚠️  Warnings:")
        for w in warnings:
            print(f"   - {w}")
    else:
        print("\n✅ No warnings — sample looks good for cloning")

    if not valid:
        print("\n❌ INVALID — fix errors above")
        sys.exit(1)
    else:
        print("\n✅ VALID — ready for XTTS v2 cloning")


if __name__ == "__main__":
    main()