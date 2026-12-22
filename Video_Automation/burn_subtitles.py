#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
burn_subtitles.py — حرق الترجمة العربية على فيديو موجود.
========================================================

    python Video_Automation/burn_subtitles.py --video final.mp4 --srt voice.srt

بيستخدم FFmpeg + libass، اللي بيتعامل مع تشكيل الحروف العربية صح.
حطّ خط عربي في assets/fonts/ عشان الترجمة تطلع بالخط اللي تحبه.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"


def main() -> None:
    p = argparse.ArgumentParser(description="حرق ترجمة SRT على فيديو.")
    p.add_argument("--video", required=True)
    p.add_argument("--srt", required=True)
    p.add_argument("--out", help="الناتج (افتراضي: <video>_sub.mp4)")
    p.add_argument("--font", default="Noto Naskh Arabic", help="اسم الخط")
    p.add_argument("--size", type=int, default=15, help="حجم الخط")
    p.add_argument("--margin", type=int, default=45, help="المسافة من تحت")
    a = p.parse_args()

    if not shutil.which("ffmpeg"):
        print("✗ FFmpeg مش متثبت.", file=sys.stderr)
        raise SystemExit(1)

    video = Path(a.video).resolve()
    srt = Path(a.srt).resolve()
    if not video.exists() or not srt.exists():
        print("✗ الفيديو أو ملف الترجمة مش موجود.", file=sys.stderr)
        raise SystemExit(1)

    out = Path(a.out) if a.out else video.with_name(video.stem + "_sub.mp4")
    style = (f"FontName={a.font},FontSize={a.size},PrimaryColour=&H00FFFFFF,"
             f"OutlineColour=&H00000000,BorderStyle=1,Outline=2.5,Shadow=0,"
             f"MarginV={a.margin},Alignment=2")

    # بنشتغل من جوه مجلد الفيديو عشان مسار الترجمة يبقى اسم ملف بسيط
    # (ده بيتفادى مشاكل المسارات اللي فيها نقطتين على ويندوز)
    sub = f"subtitles={srt.name}:force_style='{style}'"
    if FONTS.exists() and any(FONTS.iterdir()):
        sub += f":fontsdir={FONTS}"

    cmd = ["ffmpeg", "-y", "-i", str(video), "-vf", sub,
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "copy", "-movflags", "+faststart", str(out)]
    print("▸ بنحرق الترجمة ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=srt.parent)
    if r.returncode != 0:
        print(r.stderr[-3000:], file=sys.stderr)
        raise SystemExit(1)
    print(f"✓ جاهز: {out}")


if __name__ == "__main__":
    main()
