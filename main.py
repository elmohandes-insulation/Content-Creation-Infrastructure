#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main.py — الأمر الواحد.
=======================

ده نقطة الدخول الوحيدة للمستودع. بتكتب أمر واحد، وهو بينفّذ كل الخطوات ورا بعض.

    python main.py video  --idea "عزل أسطح قبل الشتا" --name ads/roof
    python main.py voice  --text "كلام التعليق" --name voice/test
    python main.py poster --title "عزل الأسطح" --subtitle "خصم 20%" --name posts/roof

كل الناتج بيتحفظ في projects/<name>/
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


# ----------------------------------------------------------------- أدوات مساعدة
def say(msg: str) -> None:
    print(f"\n▸ {msg}", flush=True)


def ok(msg: str) -> None:
    print(f"   ✓ {msg}", flush=True)


def run(args: list, quiet: bool = False) -> str:
    """بيشغّل أمر وبيوقف التنفيذ لو فشل."""
    if not quiet:
        print("   $ " + " ".join(str(a) for a in args), flush=True)
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:] if r.stdout else "", flush=True)
        print(r.stderr[-3000:] if r.stderr else "", flush=True)
        raise SystemExit(f"\n✗ الخطوة دي فشلت: {Path(str(args[1])).name}")
    return r.stdout


def project_dir(name: str) -> Path:
    d = ROOT / "projects" / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def ffprobe_duration(path: Path) -> float | None:
    """مدة الملف بالثواني، أو None لو ffprobe مش موجود."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, timeout=60,
        )
        return float(out.stdout.strip())
    except Exception:
        return None


# ------------------------------------------------------------------- كتابة السكربت
def step_script(idea: str, out: Path, model: str, seconds: int, tone: str) -> dict:
    say("الخطوة 1/5 — كتابة السكربت")
    run([PY, ROOT / "Scripts" / "script_writer.py",
         "--idea", idea, "--out", out, "--model", model,
         "--seconds", seconds, "--tone", tone])
    data = json.loads(out.read_text(encoding="utf-8"))
    ok(f"{len(data.get('scenes', []))} مشاهد — {data.get('title', '')}")
    return data


# ------------------------------------------------------------------- التعليق الصوتي
def step_voice(text: str, d: Path, voice: str, speed: float) -> Path:
    say("الخطوة 2/5 — التعليق الصوتي")
    txt = d / "voice.txt"
    txt.write_text(text, encoding="utf-8")
    wav = d / "voice.wav"
    run([PY, ROOT / "Audio" / "tts_piper.py",
         "--text-file", txt, "--out", wav, "--voice", voice, "--speed", speed])
    dur = ffprobe_duration(wav)
    ok(f"voice.wav ({dur:.1f} ثانية)" if dur else "voice.wav")
    return wav


def step_clean_voice(wav: Path) -> Path:
    clean = wav.with_name("voice_clean.wav")
    try:
        run([PY, ROOT / "Audio" / "voice_cleanup.py", "--in", wav, "--out", clean], quiet=True)
        ok("تنضيف الصوت تم")
        return clean
    except SystemExit:
        ok("تنضيف الصوت اتخطى (ffmpeg مش متاح) — هنكمل بالصوت الأصلي")
        return wav


# ------------------------------------------------------------------------- الترجمة
def step_subtitles(wav: Path, d: Path, lang: str) -> Path | None:
    say("الخطوة 3/5 — استخراج الترجمة من الصوت")
    try:
        run([PY, ROOT / "Audio" / "transcribe_whisper.py",
             "--input", wav, "--lang", lang, "--out-dir", d], quiet=True)
    except SystemExit:
        print("   ! faster-whisper مش متثبت — الفيديو هيطلع من غير ترجمة.", flush=True)
        return None
    srt = d / "voice.srt"
    if srt.exists():
        ok("voice.srt")
        return srt
    return None


# ------------------------------------------------------------------------- الصور
def step_images(d: Path, scenes: list, images_dir: Path | None, gen: bool,
                style: str) -> list:
    say("الخطوة 4/5 — صور المشاهد")
    img_dir = d / "images"
    img_dir.mkdir(exist_ok=True)

    # (أ) صور حقيقية جاهزة
    if images_dir:
        src = sorted(p for p in Path(images_dir).iterdir()
                     if p.suffix.lower() in IMAGE_EXT)
        if not src:
            raise SystemExit(f"✗ مفيش صور في {images_dir}")
        for i, p in enumerate(src, 1):
            shutil.copy(p, img_dir / f"{i:02d}{p.suffix.lower()}")
        ok(f"{len(src)} صورة من {images_dir}")
        return sorted(img_dir.iterdir())

    # (ب) صور موجودة من تشغيل سابق
    if any(img_dir.iterdir()):
        ok("الصور موجودة من قبل — هنستخدمها")
        return sorted(img_dir.iterdir())

    # (ج) توليد صور بالذكاء الاصطناعي
    if not gen:
        raise SystemExit(
            "\n✗ مفيش صور للمشاهد.\n"
            "   مرّر مجلد صورك:      --images C:\\path\\to\\photos\n"
            "   أو فعّل التوليد:       --generate-images (محتاج كارت شاشة + diffusers)"
        )

    made = []
    for sc in scenes:
        prompt = sc.get("visual_prompt") or sc.get("on_screen_text") or style
        out = img_dir / f"{sc.get('no', len(made) + 1):02d}.png"
        run([PY, ROOT / "Visuals" / "generate_image.py",
             "--prompt", f"{style}, {prompt}", "--out", out])
        made.append(out)
    ok(f"{len(made)} صورة مولّدة")
    return sorted(img_dir.iterdir())


# ------------------------------------------------------------------------ الفيديو
def step_video(d: Path, images: list, voice: Path, srt: Path | None,
               size: str, fps: int) -> Path:
    say("الخطوة 5/5 — تركيب الفيديو")
    proj_file = d / "project.json"
    proj = json.loads(proj_file.read_text(encoding="utf-8")) if proj_file.exists() else {}
    proj.update({
        "name": d.name,
        "images": [str(Path(p).relative_to(d)) for p in images],
        "voice": str(voice.relative_to(d)),
        "subtitles": str(srt.relative_to(d)) if srt else None,
        "size": [int(x) for x in size.lower().split("x")],
        "fps": fps,
    })
    proj_file.write_text(json.dumps(proj, ensure_ascii=False, indent=2), encoding="utf-8")
    run([PY, ROOT / "Video_Automation" / "assemble_video.py", "--project", d])
    final = d / "final.mp4"
    if not final.exists():
        raise SystemExit("✗ الفيديو النهائي مش موجود — شوف رسالة الخطأ فوق")
    ok("final.mp4")
    return final


# =============================================================== الأوامر التلاتة
def cmd_video(a) -> None:
    d = project_dir(a.name)
    print(f"\n📁 المشروع: {d}", flush=True)

    # السكربت
    script_file = d / "script.json"
    if a.script:
        shutil.copy(a.script, script_file)
        data = json.loads(script_file.read_text(encoding="utf-8"))
        ok(f"سكربت جاهز من {a.script}")
    else:
        data = step_script(a.idea, script_file, a.model, a.seconds, a.tone)

    voice_text = data.get("voiceover") or " ".join(
        s.get("narration", "") for s in data.get("scenes", []))
    if not voice_text.strip():
        raise SystemExit("✗ السكربت مفيهوش نص تعليق صوتي")

    wav = step_voice(voice_text, d, a.voice, a.speed)
    wav = step_clean_voice(wav)
    if a.no_subtitles:
        say("الخطوة 3/5 — الترجمة: اتخطت (--no-subtitles)")
        srt = None
    else:
        srt = step_subtitles(wav, d, a.lang)
    images = step_images(d, data.get("scenes", []), a.images, a.generate_images, a.style)
    final = step_video(d, images, wav, srt, a.size, a.fps)

    if not a.no_vertical:
        say("زيادة — نسخة عمودية للريلز والشورتس")
        try:
            run([PY, ROOT / "Video_Automation" / "vertical_export.py", "--video", final])
            ok("final_vertical.mp4")
        except SystemExit:
            print("   ! التصدير العمودي فشل — الفيديو الأفقي جاهز عادي", flush=True)

    print(f"\n✅ خلص. الفيديو في: {final}", flush=True)
    if data.get("caption"):
        print("\n📝 كابشن الفيسبوك الجاهز:\n" + data["caption"], flush=True)


def cmd_voice(a) -> None:
    d = project_dir(a.name)
    text = a.text
    if a.text_file:
        text = Path(a.text_file).read_text(encoding="utf-8")
    if not text or not text.strip():
        raise SystemExit("✗ لازم --text أو --text-file")
    wav = step_voice(text, d, a.voice, a.speed)
    if a.clean:
        wav = step_clean_voice(wav)
    if a.subtitles:
        step_subtitles(wav, d, a.lang)
    print(f"\n✅ الصوت في: {wav}", flush=True)


def cmd_poster(a) -> None:
    d = project_dir(a.name)
    say("عمل البوستر")
    out = d / "poster.png"
    args = [PY, ROOT / "Visuals" / "render_poster.py",
            "--template", a.template, "--title", a.title, "--out", out,
            "--size", a.size]
    if a.subtitle:
        args += ["--subtitle", a.subtitle]
    if a.body:
        args += ["--body", a.body]
    if a.image:
        args += ["--image", a.image]
    if a.phone:
        args += ["--phone", a.phone]
    run(args)
    ok(str(out))
    print(f"\n✅ البوستر في: {out}", flush=True)


# ------------------------------------------------------------------------ المعاملات
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="البنية التحتية لصناعة المحتوى — أمر واحد لكل نوع محتوى.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""أمثلة:
  python main.py video --idea "عزل أسطح قبل الشتا" --name ads/roof
  python main.py video --idea "..." --name ads/x --images C:\\photos\\roof
  python main.py voice --text "كلام" --name voice/x
  python main.py poster --title "عزل الأسطح" --subtitle "خصم 20%" --name posts/x
""")
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("video", help="فيديو كامل من فكرة واحدة")
    v.add_argument("--idea", required=False, help="فكرة الفيديو بالعربي")
    v.add_argument("--script", help="استخدم script.json جاهز بدل ما تولّد واحد")
    v.add_argument("--name", required=True, help="اسم المشروع، مثال: ads/roof")
    v.add_argument("--images", help="مجلد صورك الحقيقية (مستحسن لشغل العزل)")
    v.add_argument("--generate-images", action="store_true", help="ولّد الصور بالذكاء الاصطناعي")
    v.add_argument("--style", default="professional advertising photo, natural light, high detail",
                   help="ستايل الصور المولّدة")
    v.add_argument("--voice", default="ar_JO-kareem-medium", help="اسم صوت Piper")
    v.add_argument("--speed", type=float, default=1.0, help="سرعة الكلام (1.0 عادي)")
    v.add_argument("--model", default="qwen2.5:7b", help="موديل Ollama")
    v.add_argument("--seconds", type=int, default=45, help="مدة الفيديو المستهدفة بالثواني")
    v.add_argument("--tone", default="مصري بسيط ومقنع", help="نبرة الكلام")
    v.add_argument("--lang", default="ar", help="لغة الترجمة")
    v.add_argument("--size", default="1080x1920", help="مقاس الفيديو WxH")
    v.add_argument("--fps", type=int, default=30)
    v.add_argument("--no-subtitles", action="store_true", help="بدون حرق ترجمة")
    v.add_argument("--no-vertical", action="store_true", help="بدون نسخة عمودية")
    v.set_defaults(func=cmd_video)

    vo = sub.add_parser("voice", help="تعليق صوتي بس")
    vo.add_argument("--text")
    vo.add_argument("--text-file")
    vo.add_argument("--name", required=True)
    vo.add_argument("--voice", default="ar_JO-kareem-medium")
    vo.add_argument("--speed", type=float, default=1.0)
    vo.add_argument("--clean", action="store_true", help="نضّف الصوت بعد التوليد")
    vo.add_argument("--subtitles", action="store_true", help="طلّع ملف ترجمة كمان")
    vo.add_argument("--lang", default="ar")
    vo.set_defaults(func=cmd_voice)

    po = sub.add_parser("poster", help="بوستر أو بوست سوشيال ميديا")
    po.add_argument("--title", required=True)
    po.add_argument("--subtitle")
    po.add_argument("--body", help="نص التفاصيل")
    po.add_argument("--image", help="صورة خلفية أو صورة المنتج")
    po.add_argument("--phone", help="رقم التليفون اللي يظهر في التصميم")
    po.add_argument("--name", required=True)
    po.add_argument("--template", default="post", choices=["post", "poster", "thumbnail"])
    po.add_argument("--size", default="1080x1350", help="WxH")
    po.set_defaults(func=cmd_poster)
    return p


def main() -> None:
    a = build_parser().parse_args()
    if a.cmd == "video" and not (a.idea or a.script):
        raise SystemExit("✗ لازم --idea أو --script")
    a.func(a)


if __name__ == "__main__":
    main()
