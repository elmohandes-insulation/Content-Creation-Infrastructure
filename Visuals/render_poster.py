#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_poster.py — بوستر أو بوست سوشيال ميديا من قالب HTML.
===========================================================

بياخد قالب من Visuals/templates/ وبيحطّ فيه الكلام، وبيصوّره PNG بدقة عالية
بـ Chrome في وضع الـ headless. مفيش أي مكتبة إضافية محتاجة.

    python Visuals/render_poster.py --template post --title "عزل الأسطح" --subtitle "خصم 20%" --out poster.png
    python Visuals/render_poster.py --template poster --title "..." --image photo.jpg --phone 01000000000 --out s.png
"""
from __future__ import annotations

import argparse
import html
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "Visuals" / "templates"
FONTS = ROOT / "assets" / "fonts"

CHROME_CANDIDATES = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "chrome", "msedge", "microsoft-edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def die(msg: str) -> None:
    print(f"\n✗ {msg}\n", file=sys.stderr)
    raise SystemExit(1)


def find_chrome() -> str:
    for c in CHROME_CANDIDATES:
        path = shutil.which(c) or (c if Path(c).exists() else None)
        if path:
            return path
    die("مش لاقي Chrome على الجهاز.\n"
        "   نزّله من https://www.google.com/chrome/ (مجاني) وأعد المحاولة.")


def find_font() -> Path | None:
    """بيختار الخط العربي من assets/fonts — بيفضّل Cairo لأنه متغيّر الأوزان."""
    if not FONTS.exists():
        return None
    files = [p for p in sorted(FONTS.iterdir())
             if p.suffix.lower() in (".ttf", ".otf", ".woff2")]
    if not files:
        return None
    for p in files:
        if "cairo" in p.stem.lower():
            return p
    return files[0]


def build_html(template: str, values: dict, font: Path | None) -> str:
    path = TEMPLATES / f"{template}.html"
    if not path.exists():
        die(f"القالب مش موجود: {path}\n   المتاح: {[p.stem for p in TEMPLATES.glob('*.html')]}")
    page = path.read_text(encoding="utf-8")

    if font is not None:
        face = (f"@font-face{{font-family:'ArabicLocal';"
                f"src:url('{font.as_uri()}') format('truetype');"
                f"font-weight:100 900;font-display:block;}}")
    else:
        face = ""
    page = page.replace("{{FONT_FACE}}", face)

    for key, val in values.items():
        safe = html.escape(str(val)) if val is not None else ""
        page = page.replace("{{" + key + "}}", safe)
    return page


def main() -> None:
    p = argparse.ArgumentParser(description="بوستر/بوست من قالب HTML.")
    p.add_argument("--template", default="post", help="post / poster / thumbnail")
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="")
    p.add_argument("--body", default="")
    p.add_argument("--phone", default="")
    p.add_argument("--image", help="صورة خلفية أو صورة المنتج")
    p.add_argument("--size", default="", help="WxH (افتراضي: مقاس القالب)")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    chrome = find_chrome()
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    image_url = ""
    if a.image:
        img = Path(a.image).resolve()
        if not img.exists():
            die(f"الصورة مش موجودة: {img}")
        image_url = img.as_uri()

    values = {
        "TITLE": a.title, "SUBTITLE": a.subtitle, "BODY": a.body,
        "PHONE": a.phone, "IMAGE": image_url,
        "HAS_IMAGE": "has-image" if image_url else "",
    }
    page = build_html(a.template, values, find_font())

    # المقاس الافتراضي جاي من القالب نفسه
    if a.size:
        w, h = (int(x) for x in a.size.lower().split("x"))
    else:
        w, h = {"post": (1080, 1350), "poster": (1080, 1920),
                "thumbnail": (1280, 720)}.get(a.template, (1080, 1350))

    with tempfile.TemporaryDirectory() as td:
        page_file = Path(td) / "page.html"
        page_file.write_text(page, encoding="utf-8")
        cmd = [
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=1", "--default-background-color=00000000",
            f"--window-size={w},{h}", "--virtual-time-budget=4000",
            "--run-all-compositor-stages-before-draw",
            f"--screenshot={out}", page_file.as_uri(),
        ]
        if sys.platform.startswith("linux"):
            cmd.insert(1, "--no-sandbox")
        print(f"▸ بنصوّر البوستر ({w}x{h}) ...", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if not out.exists():
            print(r.stderr[-2000:], file=sys.stderr)
            die("Chrome مقدرش يصوّر الصفحة.")

    print(f"✓ البوستر جاهز: {out}")


if __name__ == "__main__":
    main()
