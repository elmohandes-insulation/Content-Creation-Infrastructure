#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
transcribe_whisper.py — تفريغ الكلام لنص + ملف ترجمة (SRT) بـ faster-whisper.
=============================================================================

    python Audio/transcribe_whisper.py --input voice.wav --lang ar
    python Audio/transcribe_whisper.py --input video.mp4 --lang ar --model medium

بيطلّع 3 ملفات:  <name>.srt  |  <name>.txt  |  <name>.vtt
أول مرة بس بينزّل الموديل من الإنترنت (حوالي 500 ميجا للـ small، 1.5 جيجا للـ medium).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def fmt_time(t: float) -> str:
    h, rem = divmod(max(t, 0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


def wrap(text: str, width: int = 42) -> str:
    """بيقسّم السطر الطويل على سطرين عشان يبان كويس في الفيديو."""
    text = " ".join(text.split())
    if len(text) <= width:
        return text
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return "\n".join(lines[:2])


def main() -> None:
    p = argparse.ArgumentParser(description="تفريغ صوت/فيديو لنص وملف ترجمة.")
    p.add_argument("--input", required=True, help="ملف الصوت أو الفيديو")
    p.add_argument("--lang", default="ar", help="اللغة (ar للعربي)")
    p.add_argument("--model", default="small", help="small / medium / large-v3")
    p.add_argument("--out-dir", help="مجلد الناتج (افتراضي: جانب الملف الأصلي)")
    p.add_argument("--name", help="اسم الملفات الناتجة (افتراضي: اسم الملف الأصلي)")
    a = p.parse_args()

    src = Path(a.input)
    if not src.exists():
        print(f"✗ الملف مش موجود: {src}", file=sys.stderr)
        raise SystemExit(1)

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("✗ faster-whisper مش متثبت.\n   ثبّته:  pip install faster-whisper",
              file=sys.stderr)
        raise SystemExit(1)

    print(f"▸ بنفرّغ الكلام من {src.name} بموديل {a.model} ... (ممكن ياخد دقايق)", flush=True)
    model = WhisperModel(a.model, device="auto", compute_type="auto")
    segments, info = model.transcribe(
        str(src), language=a.lang, vad_filter=True, beam_size=5)

    out_dir = Path(a.out_dir) if a.out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = a.name or src.stem

    srt_lines, txt_lines, vtt_lines = [], [], ["WEBVTT", ""]
    for i, seg in enumerate(segments, 1):
        text = wrap(seg.text)
        srt_lines.append(f"{i}\n{fmt_time(seg.start)} --> {fmt_time(seg.end)}\n{text}\n")
        vtt_lines.append(f"{fmt_time(seg.start)} --> {fmt_time(seg.end)}\n{text}\n")
        txt_lines.append(seg.text.strip())

    srt = out_dir / f"{stem}.srt"
    txt = out_dir / f"{stem}.txt"
    vtt = out_dir / f"{stem}.vtt"
    srt.write_text("\n".join(srt_lines), encoding="utf-8")
    txt.write_text("\n".join(txt_lines), encoding="utf-8")
    vtt.write_text("\n".join(vtt_lines), encoding="utf-8")

    print(f"✓ اللغة: {info.language} (ثقة {info.language_probability:.0%})")
    print(f"✓ {len(srt_lines)} سطر ترجمة")
    print(f"  {srt}\n  {txt}\n  {vtt}")


if __name__ == "__main__":
    main()
