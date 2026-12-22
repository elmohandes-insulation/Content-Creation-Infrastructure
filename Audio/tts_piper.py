#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tts_piper.py — تحويل النص لتعليق صوتي عربي بـ Piper.
=====================================================

    python Audio/tts_piper.py --text "كلام التعليق" --out voice.wav
    python Audio/tts_piper.py --text-file script.txt --out voice.wav --voice ar_JO-kareem-medium

أول مرة بس، نزّل صوت عربي (مرة واحدة وبيفضل عندك):
    python -m piper.download_voices ar_JO-kareem-medium --data-dir models/piper

الأصوات العربية المتاحة: ar_JO-kareem-low  |  ar_JO-kareem-medium  |  ar_JO-clartts-medium
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models" / "piper"


def die(msg: str) -> None:
    print(f"\n✗ {msg}\n", file=sys.stderr)
    raise SystemExit(1)


def find_model(voice: str, explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if not p.exists():
            die(f"ملف الصوت مش موجود: {p}")
        return p
    direct = MODELS / f"{voice}.onnx"
    if direct.exists():
        return direct
    found = sorted(MODELS.rglob("*.onnx")) if MODELS.exists() else []
    if len(found) == 1:
        return found[0]
    die(
        f"مفيش ملف صوت باسم «{voice}» في {MODELS}\n"
        f"   نزّله مرة واحدة بالأمر ده:\n"
        f"     python -m piper.download_voices {voice} --data-dir models/piper"
    )


def main() -> None:
    p = argparse.ArgumentParser(description="تحويل نص عربي لكلام بـ Piper.")
    p.add_argument("--text", help="النص المطلوب نطقه")
    p.add_argument("--text-file", help="ملف نصي فيه الكلام")
    p.add_argument("--out", required=True, help="مسار ملف الصوت الناتج (wav)")
    p.add_argument("--voice", default="ar_JO-kareem-medium", help="اسم الصوت")
    p.add_argument("--model", help="مسار ملف .onnx مباشرة")
    p.add_argument("--speed", type=float, default=1.0, help="سرعة الكلام (1.0 عادي، 1.2 أسرع)")
    a = p.parse_args()

    text = a.text
    if a.text_file:
        text = Path(a.text_file).read_text(encoding="utf-8")
    if not text or not text.strip():
        die("مفيش نص. استخدم --text أو --text-file")
    if not shutil.which("piper"):
        die("Piper مش متثبت.\n   ثبّته بالأمر:  pip install piper-tts")

    model = find_model(a.voice, a.model)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = ["piper", "-m", str(model), "-f", str(out),
           "--length-scale", f"{1.0 / max(a.speed, 0.1):.3f}"]
    print(f"▸ بنحوّل النص لكلام ({len(text)} حرف) ...", flush=True)
    r = subprocess.run(cmd, input=text, text=True, capture_output=True)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
        die("Piper فشل. شوف الرسالة اللي فوق.")
    print(f"✓ الصوت جاهز: {out}")


if __name__ == "__main__":
    main()
