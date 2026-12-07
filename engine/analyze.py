#!/usr/bin/env python3
"""
Reference Video Analyzer — extracts style recipe from a reference video.
Used by the style-creation skill to reverse-engineer editing styles.
Outputs a JSON matching the style schema (styles/SCHEMA.md).
"""

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np


def extract_frames(
    video_path: Path,
    output_dir: Path,
    fps: float = 1.0,
    max_frames: int = 300
) -> List[Path]:
    """Extract frames at given fps using ffmpeg."""
    output_dir.mkdir(parents=True, exist_ok=True)
    pattern = output_dir / "frame_%04d.jpg"

    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", f"fps={fps},scale=320:180",
        "-frames:v", str(max_frames),
        "-q:v", "2",
        str(pattern)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg frame extraction failed: {result.stderr}")

    frames = sorted(output_dir.glob("frame_*.jpg"))
    return frames


def analyze_frame_basic(frame_path: Path) -> Dict[str, float]:
    """Basic frame analysis: brightness, contrast, edge density, color stats."""
    try:
        import cv2
    except ImportError:
        subprocess.run(["pip", "install", "opencv-python-headless"], check=True)
        import cv2

    img = cv2.imread(str(frame_path))
    if img is None:
        return {}

    # Brightness (mean of V channel in HSV)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    brightness = float(np.mean(hsv[:, :, 2]))

    # Contrast (std of V channel)
    contrast = float(np.std(hsv[:, :, 2]))

    # Edge density (Canny)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edge_density = float(np.sum(edges > 0) / edges.size)

    # Color histogram (dominant hue)
    hist = cv2.calcHist([hsv], [0], None, [180], [0, 180])
    dominant_hue = float(np.argmax(hist))

    # Skin tone detection (YCrCb)
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    skin_mask = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
    skin_ratio = float(np.sum(skin_mask > 0) / skin_mask.size)

    return {
        "brightness": brightness,
        "contrast": contrast,
        "edge_density": edge_density,
        "dominant_hue": dominant_hue,
        "skin_ratio": skin_ratio,
    }


def detect_cuts(frames: List[Path], threshold: float = 0.3) -> List[int]:
    """Detect cuts by comparing consecutive frames (histogram correlation)."""
    import cv2

    cuts = [0]  # First frame is always a cut
    prev_hist = None

    for i, frame_path in enumerate(frames):
        img = cv2.imread(str(frame_path))
        if img is None:
            continue
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
        cv2.normalize(hist, hist)

        if prev_hist is not None:
            corr = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
            if corr < (1.0 - threshold):  # Significant change
                cuts.append(i)

        prev_hist = hist

    return cuts


def classify_scenes(frames: List[Path], cut_indices: List[int]) -> Dict[str, float]:
    """Classify scene types between cuts and return mix ratios."""
    scene_types = []

    for i in range(len(cut_indices)):
        start = cut_indices[i]
        end = cut_indices[i + 1] if i + 1 < len(cut_indices) else len(frames)
        segment_frames = frames[start:end]

        if not segment_frames:
            continue

        # Analyze representative frames in segment
        skin_ratios = []
        edge_densities = []
        brightnesses = []

        for f in segment_frames[::max(1, len(segment_frames)//5)]:  # Sample up to 5 frames
            analysis = analyze_frame_basic(f)
            if analysis:
                skin_ratios.append(analysis.get("skin_ratio", 0))
                edge_densities.append(analysis.get("edge_density", 0))
                brightnesses.append(analysis.get("brightness", 0))

        avg_skin = np.mean(skin_ratios) if skin_ratios else 0
        avg_edge = np.mean(edge_densities) if edge_densities else 0
        avg_brightness = np.mean(brightnesses) if brightnesses else 0

        # Classification rules
        if avg_skin > 0.15:
            scene_types.append("talking_head")
        elif avg_edge > 0.12:
            scene_types.append("graphics")
        elif avg_brightness > 120:
            scene_types.append("screen_ui")
        else:
            scene_types.append("broll")

    # Calculate mix
    total = len(scene_types)
    if total == 0:
        return {"talking_head": 0, "screen_ui": 0, "graphics": 0, "broll": 0}

    mix = {}
    for stype in ["talking_head", "screen_ui", "graphics", "broll"]:
        mix[stype] = scene_types.count(stype) / total

    return mix


def extract_palette(frames: List[Path], n_colors: int = 6) -> List[str]:
    """Extract dominant color palette using K-means on sampled frames."""
    try:
        from sklearn.cluster import KMeans
    except ImportError:
        subprocess.run(["pip", "install", "scikit-learn"], check=True)
        from sklearn.cluster import KMeans

    import cv2

    pixels = []
    for f in frames[::10]:  # Sample every 10th frame
        img = cv2.imread(str(f))
        if img is None:
            continue
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # Subsample pixels
        pixels.append(img_rgb[::7, ::7].reshape(-1, 3))

    if not pixels:
        return ["#0A0A0A", "#141414", "#F0F0F0", "#E85D04", "#FFD400", "#777777"]

    all_pixels = np.vstack(pixels)
    kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
    kmeans.fit(all_pixels)
    centers = kmeans.cluster_centers_.astype(int)

    # Convert to hex
    palette = []
    for c in centers:
        palette.append(f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}")

    return palette


def get_video_metadata(video_path: Path) -> Dict[str, Any]:
    """Get video metadata via ffprobe."""
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_streams", "-show_format", str(video_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return {}

    data = json.loads(result.stdout)
    video_stream = next((s for s in data["streams"] if s["codec_type"] == "video"), {})

    duration = float(data["format"].get("duration", 0))
    fps_str = video_stream.get("r_frame_rate", "30/1")
    num, den = map(int, fps_str.split("/"))
    fps = num / den if den else 30
    width = video_stream.get("width", 1920)
    height = video_stream.get("height", 1080)

    aspect = "16:9"
    if width == 1080 and height == 1920:
        aspect = "9:16"
    elif width == 1920 and height == 1080:
        aspect = "16:9"

    return {
        "duration": duration,
        "fps": fps,
        "width": width,
        "height": height,
        "aspect": aspect,
    }


def analyze_video(
    video_path: Path,
    sample_fps: float = 1.0,
    max_frames: int = 300
) -> Dict[str, Any]:
    """
    Full video analysis pipeline.
    Returns a style recipe dict matching styles/SCHEMA.md
    """
    print(f"🎬 Analyzing: {video_path.name}")

    with tempfile.TemporaryDirectory() as tmpdir:
        frame_dir = Path(tmpdir) / "frames"

        # 1. Metadata
        meta = get_video_metadata(video_path)
        duration = meta.get("duration", 60)
        fps = meta.get("fps", 30)
        aspect = meta.get("aspect", "16:9")
        width = meta.get("width", 1920)
        height = meta.get("height", 1080)

        print(f"   Duration: {duration:.1f}s | FPS: {fps} | Aspect: {aspect} | {width}x{height}")

        # 2. Extract frames
        print(f"   Extracting frames at {sample_fps}fps...")
        frames = extract_frames(video_path, frame_dir, fps=sample_fps, max_frames=max_frames)
        print(f"   Got {len(frames)} frames")

        if len(frames) < 10:
            raise RuntimeError("Too few frames extracted")

        # 3. Detect cuts
        print("   Detecting cuts...")
        cut_indices = detect_cuts(frames)
        cuts_per_minute = (len(cut_indices) - 1) / (duration / 60) if duration > 0 else 0
        print(f"   Found {len(cut_indices)-1} cuts → {cuts_per_minute:.1f} cuts/min")

        # 4. Classify scenes
        print("   Classifying scenes...")
        scene_mix = classify_scenes(frames, cut_indices)
        print(f"   Scene mix: {scene_mix}")

        # 5. Extract palette
        print("   Extracting color palette...")
        palette = extract_palette(frames)
        print(f"   Palette: {palette}")

        # 6. Analyze overall brightness/contrast
        all_brightness = []
        all_contrast = []
        for f in frames[::5]:
            a = analyze_frame_basic(f)
            if a:
                all_brightness.append(a["brightness"])
                all_contrast.append(a["contrast"])

        mean_brightness = np.mean(all_brightness) if all_brightness else 50
        mean_contrast = np.mean(all_contrast) if all_contrast else 30

    # Build style recipe
    format_type = "short" if aspect == "9:16" else "long"
    resolution = [width, height] if format_type == "long" else [1080, 1920]

    # Determine caption style based on format
    if format_type == "short":
        caption_mode = "karaoke_1"
        font = "Bebas Neue"
        size = 72
    else:
        caption_mode = "blocks"
        font = "Inter Medium"
        size = 36

    style = {
        "id": video_path.stem.lower().replace(" ", "-"),
        "name": video_path.stem.replace("-", " ").replace("_", " ").title(),
        "format": format_type,
        "version": 1,
        "description": f"Auto-extracted from {video_path.name}",
        "best_for": ["reference-match"],
        "aspect": aspect,
        "resolution": resolution,
        "fps": int(round(fps)),
        "pacing": {
            "cuts_per_minute": round(cuts_per_minute, 1),
            "model": "even",
            "avg_shot_seconds": round(60 / cuts_per_minute, 1) if cuts_per_minute > 0 else 10,
            "first_cut_at": 2.0,
        },
        "transitions": {
            "list": ["hard-cut"],
            "cut_probability": 0.8,
        },
        "scene_mix": scene_mix,
        "captions": {
            "mode": caption_mode,
            "font": font,
            "size": size,
            "max_words_on_screen": 3 if format_type == "short" else 12,
            "uppercase": format_type == "short",
            "base_color": "#FFFFFF",
            "highlight_color": "#FFD400",
            "position": "center" if format_type == "short" else "bottom-15",
        },
        "overlays": [],
        "palette": {
            "background": palette[0] if len(palette) > 0 else "#0A0A0A",
            "surface": palette[1] if len(palette) > 1 else "#141414",
            "text": palette[2] if len(palette) > 2 else "#F0F0F0",
            "accent": palette[3] if len(palette) > 3 else "#E85D04",
            "accent2": palette[4] if len(palette) > 4 else "#FFD400",
            "muted": palette[5] if len(palette) > 5 else "#777777",
        },
        "music": {
            "bpm": 120 if format_type == "short" else 85,
            "energy": "high" if format_type == "short" else "medium",
            "duck_db": -12,
        },
        "targets": {
            "cuts_per_minute": round(cuts_per_minute, 1),
            "mean_brightness": round(mean_brightness),
            "duration_seconds": round(duration),
            "loudness_lufs": -14,
            "scene_mix": scene_mix,
        },
        "source": "analyzed",
        "source_video": str(video_path),
    }

    return style


def main():
    import argparse
    p = argparse.ArgumentParser(description="Analyze reference video to extract style recipe")
    p.add_argument("video", help="Path to reference video")
    p.add_argument("-o", "--output", help="Output JSON file")
    p.add_argument("--fps", type=float, default=1.0, help="Sampling FPS (default: 1.0)")
    p.add_argument("--max-frames", type=int, default=300, help="Max frames to extract")
    args = p.parse_args()

    video_path = Path(args.video)
    if not video_path.exists():
        print(f"Video not found: {video_path}")
        return 1

    try:
        style = analyze_video(video_path, args.fps, args.max_frames)

        if args.output:
            out_path = Path(args.output)
        else:
            out_path = Path(f"styles/{style['format']}/{style['id']}.json")

        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w") as f:
            json.dump(style, f, indent=2)

        print(f"\n✅ Style saved: {out_path}")
        print(f"   ID: {style['id']}")
        print(f"   Format: {style['format']}")
        print(f"   Cuts/min: {style['pacing']['cuts_per_minute']}")
        print(f"   Scene mix: {style['scene_mix']}")

    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())