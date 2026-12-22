#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
assemble_video.py — تركيب الفيديو النهائي من الصور + التعليق الصوتي + الترجمة.
=============================================================================

    python Video_Automation/assemble_video.py --project projects/ads/roof

بيقرأ project.json من مجلد المشروع، وبيعمل:
  صورة لكل مشهد → حركة زوم بطيئة (Ken Burns) → انتقال fade بين المشاهد
  → يركّب الصوت → يحرق الترجمة → final.mp4
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"


def die(msg: str) -> None:
    print(f"\n✗ {msg}\n", file=sys.stderr)
    raise SystemExit(1)


def ffprobe_duration(path: Path) -> float:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, timeout=60)
        return float(out.stdout.strip())
    except Exception:
        return 0.0


def run(cmd: list, cwd: Path | None = None) -> None:
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        print("\n".join(cmd), file=sys.stderr)
        print(r.stderr[-3000:], file=sys.stderr)
        raise SystemExit(1)


def scene_durations(weights: list, total: float) -> list:
    """توزيع المدة الكلية على المشاهد بنِسَب الأوزان."""
    s = sum(weights) or len(weights)
    return [max(1.0, total * (w / s)) for w in weights]


def main() -> None:
    p = argparse.ArgumentParser(description="تركيب فيديو من صور وتعليق صوتي.")
    p.add_argument("--project", required=True, help="مجلد المشروع اللي فيه project.json")
    p.add_argument("--transition", default="fade", help="fade / wipeleft / slideup / none")
    p.add_argument("--transition-seconds", type=float, default=0.5)
    p.add_argument("--zoom", dest="zoom", action="store_true", default=True,
                   help="حركة زوم بطيئة (افتراضي مفعّلة)")
    p.add_argument("--no-zoom", dest="zoom", action="store_false")
    p.add_argument("--crf", type=int, default=20, help="جودة الفيديو (أقل = أحسن وأكبر)")
    a = p.parse_args()

    if not shutil.which("ffmpeg"):
        die("FFmpeg مش متثبت. نزّله من https://ffmpeg.org/download.html")

    proj_dir = Path(a.project).resolve()
    pj = proj_dir / "project.json"
    if not pj.exists():
        die(f"مفيش project.json في {proj_dir}")
    cfg = json.loads(pj.read_text(encoding="utf-8"))

    images = [proj_dir / i for i in cfg.get("images", [])]
    images = [i for i in images if i.exists()]
    if not images:
        die("مفيش صور في project.json أو الصور مش موجودة")

    w, h = cfg.get("size", [1080, 1920])
    fps = int(cfg.get("fps", 30))
    tail = 0.8

    voice = proj_dir / cfg["voice"] if cfg.get("voice") else None
    if voice and not voice.exists():
        voice = None
    audio_dur = ffprobe_duration(voice) if voice else 0.0
    if audio_dur <= 0:
        print("! مفيش تعليق صوتي — هنعمل فيديو صامت بمدة 4 ثواني لكل صورة", flush=True)
        audio_dur = 4.0 * len(images)

    n = len(images)
    trans = 0.0 if a.transition == "none" or n == 1 else max(0.0, a.transition_seconds)
    total = audio_dur + tail + trans * (n - 1)

    # أوزان المدة من السكربت لو موجودة
    weights = [1.0] * n
    scenes = cfg.get("scenes") or []
    if len(scenes) == n:
        weights = [float(s.get("seconds") or 1) for s in scenes]
    durs = scene_durations(weights, total)

    tmp = proj_dir / ".build"
    tmp.mkdir(exist_ok=True)

    # ---------- 1) تصنيع كل مشهد ----------
    clips = []
    for i, (img, dur) in enumerate(zip(images, durs), 1):
        out = tmp / f"scene_{i:02d}.mp4"
        frames = max(1, int(round(dur * fps)))
        if a.zoom:
            vf = (
                f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,"
                f"crop={w*2}:{h*2},"
                f"zoompan=z='min(1+0.0011*on,1.14)'"
                f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                f":d=1:s={w}x{h}:fps={fps},"
                f"format=yuv420p"
            )
        else:
            vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
                  f"crop={w}:{h},fps={fps},format=yuv420p")
        run(["ffmpeg", "-y", "-loop", "1", "-i", img, "-t", f"{dur:.3f}",
             "-vf", vf, "-frames:v", str(frames), "-r", str(fps),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf + 4),
             "-pix_fmt", "yuv420p", out])
        clips.append(out)
        print(f"   ✓ مشهد {i}/{n} ({dur:.1f}ث)", flush=True)

    # ---------- 2) وصل المشاهد بانتقالات ----------
    silent = tmp / "silent.mp4"
    if n == 1:
        shutil.copy(clips[0], silent)
    elif trans > 0:
        inputs, filt = [], []
        for c in clips:
            inputs += ["-i", str(c)]
        prev, off = "[0:v]", 0.0
        for i in range(1, n):
            off += durs[i - 1] - trans
            label = f"[v{i}]"
            filt.append(f"{prev}[{i}:v]xfade=transition={a.transition}"
                        f":duration={trans:.3f}:offset={off:.3f}{label}")
            prev = label
        run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt),
             "-map", prev, "-c:v", "libx264", "-preset", "veryfast",
             "-crf", str(a.crf + 2), "-pix_fmt", "yuv420p", silent])
    else:
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
             "-c", "copy", silent], cwd=tmp)

    # ---------- 3) الصوت + الترجمة ----------
    final = proj_dir / "final.mp4"
    cmd = ["ffmpeg", "-y", "-i", silent]
    if voice:
        cmd += ["-i", voice]

    vf = None
    srt_rel = cfg.get("subtitles")
    if srt_rel and (proj_dir / srt_rel).exists():
        style = ("FontName=Noto Naskh Arabic,FontSize=15,PrimaryColour=&H00FFFFFF,"
                 "OutlineColour=&H00000000,BorderStyle=1,Outline=2.5,Shadow=0,"
                 "MarginV=45,Alignment=2")
        sub = f"subtitles={srt_rel}:force_style='{style}'"
        if FONTS.exists() and any(FONTS.iterdir()):
            sub += f":fontsdir={FONTS.name}"
        vf = sub
        print("   ✓ الترجمة هتتحرق على الفيديو", flush=True)

    if vf:
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf),
                "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]

    if voice:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest",
                "-af", "apad=pad_dur=0.8"]
    cmd += ["-movflags", "+faststart", final]

    # التشغيل من جوه مجلد المشروع عشان مسارات الترجمة تبقى بسيطة
    run(cmd, cwd=proj_dir)

    dur = ffprobe_duration(final)
    size_mb = final.stat().st_size / 1e6
    print(f"\n✅ final.mp4 — {dur:.1f} ثانية، {size_mb:.1f} ميجا")
    print(f"   {final}")


if __name__ == "__main__":
    main()
