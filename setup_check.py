#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
setup_check.py — بيتأكد إن كل الأدوات متثبتة قبل ما تبدأ.
=========================================================

    python setup_check.py
"""
from __future__ import annotations

import importlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GREEN, RED, YELLOW, RESET = "\033[92m", "\033[91m", "\033[93m", "\033[0m"


def mark(ok: bool) -> str:
    return f"{GREEN}✓{RESET}" if ok else f"{RED}✗{RESET}"


def have_cmd(name: str) -> bool:
    return shutil.which(name) is not None


def have_mod(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except Exception:
        return False



def plain_answer() -> str:
    """سطر واحد يقول له بالبلدي إيه اللي هيشتغل على جهازه وإيه اللي لأ."""
    def ok(name: str, yes: bool) -> str:
        return f"{name} {'✅' if yes else '❌'}"

    ffmpeg_ok = have_cmd("ffmpeg")
    chrome_ok = any(have_cmd(c) for c in
                    ("google-chrome", "chromium", "chrome", "msedge", "chromium-browser"))

    ollama_ok = False
    try:
        import json
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as r:
            ollama_ok = bool(json.load(r).get("models"))
    except Exception:
        ollama_ok = False

    gpu_ok = False
    if have_mod("torch"):
        try:
            import torch
            gpu_ok = torch.cuda.is_available()
        except Exception:
            gpu_ok = False

    items = [
        ok("كتابة السكربت", ollama_ok),
        ok("التعليق الصوتي", have_mod("piper")),
        ok("الترجمة", have_mod("faster_whisper")),
        ok("البوسترات", chrome_ok),
        ok("تركيب الفيديو", ffmpeg_ok),
        ok("توليد الصور", have_mod("diffusers") and gpu_ok),
    ]
    return "يعني على جهازك: " + " · ".join(items)


def main() -> None:
    print("\n🏗️  فحص إعداد المستودع\n" + "=" * 46)
    problems = []

    # بايثون
    v = sys.version_info
    ok = v >= (3, 9)
    print(f"{mark(ok)} Python {v.major}.{v.minor}  (محتاج 3.9 أو أحدث)")
    if not ok:
        problems.append("نزّل بايثون أحدث من python.org")

    # FFmpeg
    ok = have_cmd("ffmpeg")
    print(f"{mark(ok)} FFmpeg")
    if not ok:
        problems.append("نزّل FFmpeg من ffmpeg.org وحط مجلد bin في الـ PATH")

    ok = have_cmd("ffprobe")
    print(f"{mark(ok)} ffprobe (بييجي مع FFmpeg)")

    # Ollama
    ok = False
    try:
        import urllib.request
        import json
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as r:
            models = [m["name"] for m in json.load(r).get("models", [])]
        ok = bool(models)
        print(f"{mark(ok)} Ollama شغّال — الموديلات: {', '.join(models) or 'مفيش'}")
        if not models:
            problems.append("نزّل موديل:  ollama pull qwen2.5:7b")
    except Exception:
        print(f"{mark(False)} Ollama مش شغّال")
        problems.append("نزّل Ollama من ollama.com/download وشغّله، وبعدها: ollama pull qwen2.5:7b")

    # مكتبات بايثون
    print("\nمكتبات بايثون:")
    for mod, pkg, need in [
        ("piper", "piper-tts", "الصوت (تحويل النص لكلام)"),
        ("faster_whisper", "faster-whisper", "الترجمة (تفريغ الكلام)"),
        ("rembg", "rembg", "إزالة خلفية الصور"),
        ("moviepy", "moviepy", "تعديلات الفيديو المتقدمة (اختياري)"),
        ("diffusers", "diffusers", "توليد الصور (اختياري - محتاج كارت شاشة)"),
    ]:
        ok = have_mod(mod)
        extra = "" if ok or pkg == "moviepy" or pkg == "diffusers" else "  ← مهم"
        print(f"  {mark(ok)} {pkg:16} — {need}{extra}")
        if not ok and pkg in ("piper-tts", "faster-whisper", "rembg"):
            problems.append(f"pip install {pkg}")

    # Chrome (للبوسترات)
    print("\nأدوات التصميم:")
    chrome = any(have_cmd(c) for c in
                 ("google-chrome", "chromium", "chrome", "msedge", "chromium-browser"))
    print(f"  {mark(chrome)} Chrome / Edge — لعمل البوسترات")
    if not chrome:
        problems.append("نزّل Google Chrome من google.com/chrome (مجاني)")

    # خط عربي
    fonts = ROOT / "assets" / "fonts"
    found = [p.name for p in fonts.glob("*") if p.suffix.lower() in (".ttf", ".otf")] \
        if fonts.exists() else []
    print(f"  {mark(bool(found))} خط عربي — {', '.join(found) if found else 'مفيش (شوف assets/fonts/README.md)'}")

    # الخلاصة
    print("\n" + "=" * 46)
    if problems:
        print(f"{YELLOW}محتاج تعمل الحاجات دي:{RESET}")
        for i, p in enumerate(problems, 1):
            print(f"  {i}. {p}")
        print("\nوبعدها شغّل:  python setup_check.py  تاني")

    # سطر واحد بالعربي البسيط: إيه اللي هيشتغل على جهازك وإيه اللي لأ
    print("\n" + "-" * 46)
    print(plain_answer())
    print("-" * 46)
    if not problems:
        print('\nابدأ بـ:  python main.py video --idea "فكرة الفيديو" --name ads/first')


if __name__ == "__main__":
    main()
