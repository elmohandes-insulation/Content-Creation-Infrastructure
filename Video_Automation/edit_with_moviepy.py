#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
edit_with_moviepy.py — تعديلات متقدمة بـ MoviePy (اختياري).
==========================================================

MoviePy مكتبة بايثون للمونتاج بالكود. استخدمها لو عايز حاجة مش موجودة في
السكربتات التانية، زي: إضافة لوجو، تسريع مقطع، قص جزء، دمج فيديوهين.

    pip install moviepy
    python Video_Automation/edit_with_moviepy.py --video final.mp4 --logo logo.png

أمثلة جوه الملف: logo / speed / trim / concat — شوف الدالة اللي تحت.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(description="تعديلات MoviePy المتقدمة.")
    p.add_argument("--video", required=True)
    p.add_argument("--out", default="edited.mp4")
    p.add_argument("--logo", help="صورة لوجو تتحط في الركن")
    p.add_argument("--logo-ratio", type=float, default=0.14,
                   help="عرض اللوجو كنسبة من عرض الفيديو")
    p.add_argument("--speed", type=float, default=1.0, help="1.0 عادي، 1.25 أسرع")
    p.add_argument("--trim", nargs=2, type=float, metavar=("FROM", "TO"),
                   help="اقص من الثانية كام لكام")
    a = p.parse_args()

    try:
        from moviepy import VideoFileClip, ImageClip, CompositeVideoClip
    except ImportError:
        print("✗ MoviePy مش متثبت.\n   ثبّته:  pip install moviepy", file=sys.stderr)
        raise SystemExit(1)

    src = Path(a.video)
    if not src.exists():
        print(f"✗ مش موجود: {src}", file=sys.stderr)
        raise SystemExit(1)

    clip = VideoFileClip(str(src))

    if a.trim:
        start, end = a.trim
        clip = clip.subclipped(start, end)
        print(f"▸ قصصنا من {start} لـ {end}")

    if a.speed != 1.0:
        clip = clip.with_speed_scaled(a.speed)
        print(f"▸ السرعة بقت {a.speed}x")

    if a.logo:
        logo = ImageClip(a.logo)
        logo = logo.resized(width=int(clip.w * a.logo_ratio))
        logo = logo.with_duration(clip.duration).with_position((28, 28))
        clip = CompositeVideoClip([clip, logo])
        print("▸ اللوجو اتحط")

    clip.write_videofile(a.out, codec="libx264", audio_codec="aac",
                         preset="medium", threads=4)
    print(f"✓ جاهز: {a.out}")


if __name__ == "__main__":
    main()
