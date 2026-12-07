#!/usr/bin/env python3
"""
Voice Similarity Measurement
Compares synthesized speech to reference sample using speaker embeddings.
Target: 90-99% cosine similarity for XTTS v2.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Tuple, Dict, Any
import numpy as np


def extract_embedding(audio_path: Path, model_path: Path = None) -> np.ndarray:
    """
    Extract speaker embedding from audio using XTTS v2 model.
    """
    try:
        from TTS.api import TTS
        import torch
    except ImportError:
        print("Installing TTS...")
        subprocess.run([sys.executable, "-m", "pip", "install", "TTS"], check=True)
        from TTS.api import TTS
        import torch

    if model_path is None:
        candidates = [
            Path.home() / ".local" / "share" / "tts" / "tts_models--multilingual--multi-dataset--xtts_v2",
            Path.home() / ".cache" / "tts" / "tts_models--multilingual--multi-dataset--xtts_v2",
        ]
        for c in candidates:
            if c.exists() and (c / "config.json").exists():
                model_path = c
                break

    if model_path is None:
        raise RuntimeError("XTTS v2 model not found. Run clone.py first to download.")

    tts = TTS(model_path=str(model_path), config_path=str(model_path / "config.json"))
    tts.to("cuda" if torch.cuda.is_available() else "cpu")

    # Get speaker embedding
    embedding = tts.synthesizer.tts_model.get_speaker_embedding(str(audio_path))
    return embedding.cpu().numpy()


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    a_norm = a / (np.linalg.norm(a) + 1e-8)
    b_norm = b / (np.linalg.norm(b) + 1e-8)
    return float(np.dot(a_norm, b_norm))


def compare_voices(
    reference_path: Path,
    synthesized_path: Path,
    model_path: Path = None
) -> Dict[str, Any]:
    """
    Compare two audio files and return similarity metrics.
    """
    print(f"🔍 Extracting embedding from reference: {reference_path.name}")
    ref_emb = extract_embedding(reference_path, model_path)

    print(f"🔍 Extracting embedding from synthesized: {synthesized_path.name}")
    syn_emb = extract_embedding(synthesized_path, model_path)

    similarity = cosine_similarity(ref_emb, syn_emb)

    # Quality thresholds
    if similarity >= 0.95:
        quality = "EXCELLENT (95%+)"
    elif similarity >= 0.90:
        quality = "GOOD (90-95%)"
    elif similarity >= 0.85:
        quality = "ACCEPTABLE (85-90%)"
    elif similarity >= 0.80:
        quality = "POOR (80-85%)"
    else:
        quality = "FAIL (<80%)"

    return {
        "cosine_similarity": similarity,
        "similarity_percent": similarity * 100,
        "quality_rating": quality,
        "reference_embedding_norm": float(np.linalg.norm(ref_emb)),
        "synthesized_embedding_norm": float(np.linalg.norm(syn_emb)),
        "target_met": similarity >= 0.90,
    }


def compare_to_profile(
    profile_path: Path,
    synthesized_path: Path
) -> Dict[str, Any]:
    """
    Compare synthesized audio to a saved voice profile.
    """
    with open(profile_path) as f:
        profile = json.load(f)

    ref_wav = Path(profile["reference_wav"])
    if not ref_wav.exists():
        # Fallback to source sample
        ref_wav = Path(profile["source_sample"])

    return compare_voices(ref_wav, synthesized_path)


def batch_evaluate(
    profile_path: Path,
    synthesized_dir: Path,
    pattern: str = "*.wav"
) -> list:
    """
    Evaluate all wav files in a directory against a profile.
    """
    results = []
    for wav in sorted(synthesized_dir.glob(pattern)):
        try:
            result = compare_to_profile(profile_path, wav)
            result["file"] = str(wav)
            results.append(result)
            status = "✅" if result["target_met"] else "❌"
            print(f"  {status} {wav.name}: {result['similarity_percent']:.1f}% — {result['quality_rating']}")
        except Exception as e:
            print(f"  ❌ {wav.name}: ERROR - {e}")
            results.append({"file": str(wav), "error": str(e)})
    return results


def main():
    import argparse
    p = argparse.ArgumentParser(description="Measure voice cloning similarity (target 90-99%)")
    p.add_argument("reference", help="Reference audio file (original sample)")
    p.add_argument("synthesized", help="Synthesized audio file or directory")
    p.add_argument("--profile", help="Voice profile JSON (alternative to reference)")
    p.add_argument("--batch", action="store_true", help="Treat synthesized as directory")
    args = p.parse_args()

    ref_path = Path(args.reference)
    syn_path = Path(args.synthesized)

    if args.profile:
        profile_path = Path(args.profile)
        if args.batch:
            results = batch_evaluate(profile_path, syn_path)
            passed = sum(1 for r in results if r.get("target_met"))
            print(f"\n📊 Batch Results: {passed}/{len(results)} meet 90% target")
        else:
            result = compare_to_profile(profile_path, syn_path)
            print(f"\n📊 Similarity: {result['similarity_percent']:.1f}% — {result['quality_rating']}")
            print(f"   Target (90%): {'✅ MET' if result['target_met'] else '❌ NOT MET'}")
    else:
        if not ref_path.exists():
            print(f"Reference not found: {ref_path}")
            sys.exit(1)
        if args.batch:
            # Need a reference file for batch; use first file as reference?
            print("Batch mode requires --profile")
            sys.exit(1)
        if not syn_path.exists():
            print(f"Synthesized not found: {syn_path}")
            sys.exit(1)

        result = compare_voices(ref_path, syn_path)
        print(f"\n📊 Similarity: {result['similarity_percent']:.1f}% — {result['quality_rating']}")
        print(f"   Target (90%): {'✅ MET' if result['target_met'] else '❌ NOT MET'}")


if __name__ == "__main__":
    main()