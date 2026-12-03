# Version: 1.0
# Changelog: v1.0 (2026-12-03) - Safe 360p credit-capped batch runner for gflow-cli.
"""
Batch-generate 360p silent video clips using gflow-cli (Omni 1.2 Flash)
with hard --max-credits guard and automatic output naming into 01_原始影片/.
"""

import argparse
import json
import subprocess
import time
from pathlib import Path


def run_shot(project_id: str, shot: dict, out_dir: Path, cooldown: int = 8):
    sid = shot["id"]
    dur = int(shot.get("duration", 6))
    prompt = shot["prompt"]
    start_frame = shot.get("start_frame")
    out_mp4 = out_dir / f"{sid}.mp4"

    if out_mp4.exists() and out_mp4.stat().st_size > 50_000:
        print(f"[SKIP] {out_mp4.name} already exists.")
        return

    # 360p costs ~1 credit/sec (vs 3 credits/sec for 720p). Add +2 buffer for safety cap.
    max_credits = dur + 2
    cmd = ["gflow", "video"]
    if start_frame:
        cmd += ["i2v", "--start-frame", start_frame]
    else:
        cmd += ["t2v"]

    cmd += [
        "--project", project_id,
        "--model", "omni-1.2-flash",
        "--resolution", "360p",
        "--duration", str(dur),
        "--max-credits", str(max_credits),
        "--prompt", f"{prompt} Strictly silent video, no speech, no dialogue.",
        "--out", str(out_mp4),
    ]
    print(f"[RUN] {sid} ({dur}s, 360p, cap={max_credits} pts) -> {out_mp4.name}")
    subprocess.run(cmd, check=True)
    time.sleep(cooldown)


def main():
    ap = argparse.ArgumentParser(description="Safe 360p credit-capped gflow-cli batch runner")
    ap.add_argument("--project", required=True, help="Google Flow project UUID")
    ap.add_argument("--manifest", required=True, help="Path to shots_manifest.json")
    ap.add_argument("--out-dir", default="01_原始影片", help="Output folder for downloaded MP4s")
    ap.add_argument("--cooldown", type=int, default=8, help="Seconds between shots")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    for shot in data.get("shots", []):
        run_shot(args.project, shot, out_dir, cooldown=args.cooldown)
    print("Batch finished!")


if __name__ == "__main__":
    main()
