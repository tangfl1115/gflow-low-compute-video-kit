# Version: 1.0
# Changelog: v1.0 (2026-12-03) - Pure-CPU FFmpeg 360p -> 1080p Lanczos+CAS upscaler & master muxer.
"""
Zero-GPU pure-CPU pipeline:
1. Normalize & upscale 360p MP4 clips to crisp 1920x1080 (Lanczos + CAS sharpening)
2. Concat via MPEG-TS to eliminate cross-clip PTS drift
3. Mux external voiceover WAV and export both Clean Master & Hardsub Master
"""

import argparse
import subprocess
from pathlib import Path


def upscale_clip(src: Path, dst_ts: Path, fps: int = 24):
    vf = (
        f"fps={fps},scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int,"
        "cas=strength=0.45,unsharp=3:3:0.35:3:3:0.0,setpts=PTS-STARTPTS"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-vf", vf, "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts",
            str(dst_ts),
        ],
        check=True,
    )


def main():
    ap = argparse.ArgumentParser(description="Pure-CPU 360p -> 1080p upscaler & dual master builder")
    ap.add_argument("--input-dir", required=True, help="Directory with 360p MP4 clips (sorted by name)")
    ap.add_argument("--audio", required=True, help="Master voiceover WAV/MP3")
    ap.add_argument("--ass", default="", help="Optional ASS subtitle file for hardsub master")
    ap.add_argument("--out-dir", default="04_成片輸出", help="Output folder")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    tmp_dir = out_dir / "_ts_upscaled"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    clips = sorted(in_dir.glob("*.mp4"))
    if not clips:
        raise SystemExit(f"No MP4 clips found in {in_dir}")

    ts_list = []
    for c in clips:
        ts_p = tmp_dir / f"{c.stem}.ts"
        print(f"[CPU UPSCALE 360p->1080p] {c.name} -> {ts_p.name}")
        upscale_clip(c, ts_p)
        ts_list.append(ts_p)

    concat_spec = "concat:" + "|".join(str(p) for p in ts_list)
    clean_mp4 = out_dir / "master_1080p_clean.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", concat_spec, "-i", args.audio,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(clean_mp4),
        ],
        check=True,
    )
    print(f"[DONE] Clean Master: {clean_mp4}")

    if args.ass:
        hard_mp4 = out_dir / "master_1080p_hardsub.mp4"
        ass_esc = str(Path(args.ass).resolve()).replace("\\", "/").replace(":", "\\:")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(clean_mp4),
                "-vf", f"ass='{ass_esc}'",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart",
                str(hard_mp4),
            ],
            check=True,
        )
        print(f"[DONE] Hardsub Master: {hard_mp4}")


if __name__ == "__main__":
    main()
