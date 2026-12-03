# Version: 1.0
# Changelog: v1.0 (2026-12-03) - Voiceover-first timing measurer (maps real audio to Omni 1.2 integer seconds).
"""
Measure each recorded voiceover clip via ffprobe and map it to the tightest
legal integer duration (3s - 15s) supported by Google Flow Omni 1.2 Flash.
"""

import argparse
import json
import math
import subprocess
from pathlib import Path


def probe_sec(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def main():
    ap = argparse.ArgumentParser(description="Measure voiceover clips & recommend Omni 1.2 integer seconds")
    ap.add_argument("--audio-dir", required=True, help="Folder of segmented WAV/MP3 recordings")
    ap.add_argument("--out", default="shots_timing.json", help="Output timing JSON")
    args = ap.parse_args()

    rows = []
    for p in sorted(Path(args.audio_dir).glob("*.*")):
        if p.suffix.lower() not in (".wav", ".mp3", ".m4a"):
            continue
        sec = probe_sec(p)
        target_int = max(3, min(15, math.ceil(sec + 0.35)))
        rows.append({"file": p.name, "audio_sec": round(sec, 3), "omni_duration_sec": target_int})
        print(f"{p.name}: {sec:.2f}s -> Omni {target_int}s")

    Path(args.out).write_text(json.dumps({"clips": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved timing map to {args.out}")


if __name__ == "__main__":
    main()
