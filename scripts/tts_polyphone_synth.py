# Version: 1.0
# Changelog: v1.0 (2026-12-03) - Microsoft zh-TW edge-tts synthesizer with dual-track polyphone & English normalization.
"""
Synthesize zh-TW voiceover with zh-TW-HsiaoChenNeural (stable fallback when YunJheNeural times out),
keeping authentic Traditional Chinese for subtitles while normalizing polyphones & English terms for TTS.
"""

import argparse
import asyncio
import json
import re
from pathlib import Path
import edge_tts

TTS_FIXES = [
    ("重新命名", "崇新命名"), ("重複", "崇複"), ("調整", "條整"), ("長大", "掌大"),
    ("功不可沒", "功不可墨"), ("360p", "三六零 P"), ("720p", "七二零 P"), ("1080p", "一零八零 P"),
    ("G4", "G 四"), ("T4", "T 四"), ("CPU", "C P U"), ("GPU", "G P U"),
    ("gflow-cli", "G flow C L I"), ("FastAPI", "Fast A P I"), ("CDP", "C D P"),
    ("「", ""), ("」", ""), ("——", "，"), ("：", "，"), ("、", "，"),
]


def clean_tts(text: str) -> str:
    for old, new in TTS_FIXES:
        text = text.replace(old, new)
    return re.sub(r"\s+", " ", text).strip()


async def run(manifest_path: Path, out_dir: Path, voice: str, rate: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    for shot in data.get("shots", []):
        sid = shot["id"]
        raw = shot.get("narration", "")
        if not raw:
            continue
        tts_txt = clean_tts(raw)
        out_mp3 = out_dir / f"{sid}.mp3"
        comm = edge_tts.Communicate(tts_txt, voice, rate=rate)
        await asyncio.wait_for(comm.save(str(out_mp3)), timeout=25)
        print(f"[TTS OK] {out_mp3.name}: {raw}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", default="03_字幕與音訊")
    ap.add_argument("--voice", default="zh-TW-HsiaoChenNeural")
    ap.add_argument("--rate", default="-10%")
    args = ap.parse_args()
    asyncio.run(run(Path(args.manifest), Path(args.out_dir), args.voice, args.rate))


if __name__ == "__main__":
    main()
