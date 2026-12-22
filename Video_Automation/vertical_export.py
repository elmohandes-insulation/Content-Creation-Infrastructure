#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vertical_export.py — تحويل فيديو أفقي لعمودي 9:16 (ريلز / شورتس / تيك توك).
==========================================================================

الطريقة: الفيديو الأصلي في النص، وخلفه نسخة مكبّرة ومموّهة من نفس الفيديو،
عشان مفيش مساحات سودا.

    python Video_Automation/vertical_export.py --video final.mp4
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(description="تصدير نسخة عمودية 1080x1920.")
    p.add_argument("--video", required=True)
    p.add_argument("--out", help="الناتج (افتراضي: <video>_vertical.mp4)")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--blur", type=int, default=28, help="قوة التمويه في الخلفية")
    a = p.parse_args()

    if not shutil.which("ffmpeg"):
        print("✗ FFmpeg مش متثبت.", file=sys.stderr)
        raise SystemExit(1)

    src = Path(a.video).resolve()
    if not src.exists():
        print(f"✗ مش موجود: {src}", file=sys.stderr)
        raise SystemExit(1)
    out = Path(a.out) if a.out else src.with_name(src.stem + "_vertical.mp4")
    w, h = (int(x) for x in a.size.lower().split("x"))

    fc = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},gblur=sigma={a.blur}[bgb];"
        f"[fg]scale={w}:-2[fgs];"
        f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]"
    )
    cmd = ["ffmpeg", "-y", "-i", str(src), "-filter_complex", fc,
           "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium",
           "-crf", "20", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", str(out)]
    print(f"▸ بنصدّر نسخة عمودية {w}x{h} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:], file=sys.stderr)
        raise SystemExit(1)
    print(f"✓ جاهز: {out}")


if __name__ == "__main__":
    main()
