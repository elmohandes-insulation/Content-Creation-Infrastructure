#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
voice_cleanup.py — تنضيف التعليق الصوتي بـ FFmpeg.
===================================================

بيعمل 3 حاجات: يشيل الزنين والضوضاء، يظبّط مستوى الصوت، ويقص السكوت من الأول والآخر.

    python Audio/voice_cleanup.py --in voice.wav --out voice_clean.wav
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# سلسلة الفلاتر: قطع الترددات الواطية → تقليل الضوضاء → معايرة الصوت → قص السكوت
FILTERS = (
    "highpass=f=80,"
    "afftdn=nf=-25,"
    "loudnorm=I=-16:TP=-1.5:LRA=11,"
    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.1,"
    "areverse,"
    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.1,"
    "areverse"
)
PLAIN = "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11"


def main() -> None:
    p = argparse.ArgumentParser(description="تنضيف الصوت (ضوضاء + مستوى + سكوت).")
    p.add_argument("--in", dest="inp", required=True, help="ملف الصوت الأصلي")
    p.add_argument("--out", required=True, help="ملف الصوت الناتج")
    p.add_argument("--no-trim", action="store_true", help="من غير قص السكوت")
    a = p.parse_args()

    if not shutil.which("ffmpeg"):
        print("✗ FFmpeg مش متثبت. نزّله من https://ffmpeg.org/download.html", file=sys.stderr)
        raise SystemExit(1)

    src, dst = Path(a.inp), Path(a.out)
    if not src.exists():
        print(f"✗ الملف مش موجود: {src}", file=sys.stderr)
        raise SystemExit(1)
    dst.parent.mkdir(parents=True, exist_ok=True)

    filters = PLAIN if a.no_trim else FILTERS
    cmd = ["ffmpeg", "-y", "-i", str(src), "-af", filters,
           "-ar", "44100", "-ac", "1", str(dst)]
    print("▸ بننضّف الصوت ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2500:], file=sys.stderr)
        raise SystemExit(1)
    print(f"✓ الصوت النضيف: {dst}")


if __name__ == "__main__":
    main()
