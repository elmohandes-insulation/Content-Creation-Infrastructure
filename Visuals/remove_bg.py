#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
remove_bg.py — إزالة خلفية الصورة بـ rembg.
===========================================

    python Visuals/remove_bg.py --in photo.jpg --out cut.png
    python Visuals/remove_bg.py --in-dir photos/ --out-dir photos_cut/

أول مرة بس بينزّل موديل صغير (حوالي 170 ميجا) من الإنترنت.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main() -> None:
    p = argparse.ArgumentParser(description="إزالة خلفية صورة أو مجلد صور.")
    p.add_argument("--in", dest="inp", help="ملف صورة")
    p.add_argument("--out", help="ملف الناتج (PNG بخلفية شفافة)")
    p.add_argument("--in-dir", help="مجلد صور")
    p.add_argument("--out-dir", help="مجلد الناتج")
    p.add_argument("--model", default="u2net", help="u2net / isnet-general-use / birefnet-general")
    a = p.parse_args()

    if not a.inp and not a.in_dir:
        print("✗ لازم --in أو --in-dir", file=sys.stderr)
        raise SystemExit(1)

    try:
        from rembg import remove, new_session
    except ImportError:
        print("✗ rembg مش متثبت.\n   ثبّته:  pip install rembg onnxruntime", file=sys.stderr)
        raise SystemExit(1)

    from PIL import Image

    session = new_session(a.model)

    jobs = []
    if a.inp:
        out = Path(a.out or (Path(a.inp).with_suffix(".png")))
        jobs.append((Path(a.inp), out))
    else:
        src_dir = Path(a.in_dir)
        out_dir = Path(a.out_dir or f"{src_dir}_cut")
        out_dir.mkdir(parents=True, exist_ok=True)
        for f in sorted(src_dir.iterdir()):
            if f.suffix.lower() in IMAGE_EXT:
                jobs.append((f, out_dir / f"{f.stem}.png"))

    if not jobs:
        print("✗ مفيش صور في المجلد", file=sys.stderr)
        raise SystemExit(1)

    for src, dst in jobs:
        if not src.exists():
            print(f"! مش موجود: {src}", file=sys.stderr)
            continue
        print(f"▸ {src.name} ...", flush=True)
        dst.parent.mkdir(parents=True, exist_ok=True)
        result = remove(Image.open(src), session=session)
        result.save(dst)
        print(f"  ✓ {dst}")

    print(f"\n✓ خلص — {len(jobs)} صورة")


if __name__ == "__main__":
    main()
