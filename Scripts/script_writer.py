#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
script_writer.py — بيكتب سكربت فيديو كامل من فكرة واحدة.
==========================================================

بيستخدم Ollama (موديل شغّال على جهازك) عشان يطلّع سكربت عربي مقسّم مشاهد،
وبيحفظه في ملف JSON جاهز يشتغل عليه باقي المستودع.

    python Scripts/script_writer.py --idea "عزل أسطح قبل الشتا" --out projects/x/script.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

OLLAMA = "http://127.0.0.1:11434"
ROOT = Path(__file__).resolve().parent


def die(msg: str) -> None:
    print(f"\n✗ {msg}\n", file=sys.stderr)
    raise SystemExit(1)


def ollama_up() -> list:
    """بيرجّع قائمة الموديلات المتاحة، أو بيوقف لو Ollama مش شغّال."""
    try:
        with urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=5) as r:
            return [m.get("name", "") for m in json.load(r).get("models", [])]
    except (urllib.error.URLError, OSError, ValueError):
        die(
            "Ollama مش شغّال.\n"
            "   نزّله من https://ollama.com/download وبعدين افتح Terminal واكتب:\n"
            "     ollama pull qwen2.5:7b\n"
            "   وبعدها شغّله:  ollama serve"
        )


def ask(model: str, prompt: str, system: str) -> str:
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.8, "num_predict": 2000},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA}/api/generate", data=body,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r).get("response", "")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")[:300]
        if e.code == 404:
            die(f"الموديل «{model}» مش موجود على جهازك.\n"
                f"   نزّله بالأمر:  ollama pull {model}\n   ({detail})")
        die(f"Ollama رجّع خطأ {e.code}: {detail}")


def parse_json(raw: str) -> dict:
    """بيستخرج JSON من رد الموديل حتى لو حطّ كلام حواليه."""
    raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    start, end = raw.find("{"), raw.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(raw[start:end + 1])
        except json.JSONDecodeError:
            pass
    die("الموديل رجّع رد مش مفهوم. جرّب تاني، أو جرّب موديل أكبر.")


def normalise(data: dict, seconds: int) -> dict:
    """بيضمن إن كل الحقول المطلوبة موجودة وبالشكل الصح."""
    scenes = data.get("scenes") or data.get("مشاهد") or []
    if not isinstance(scenes, list) or not scenes:
        die("السكربت اللي رجع من الموديل مفيهوش مشاهد. جرّب تاني.")

    clean = []
    for i, sc in enumerate(scenes, 1):
        if not isinstance(sc, dict):
            continue
        clean.append({
            "no": i,
            "seconds": int(sc.get("seconds") or sc.get("ثواني") or max(2, seconds // len(scenes))),
            "narration": str(sc.get("narration") or sc.get("voiceover") or sc.get("تعليق") or "").strip(),
            "on_screen_text": str(sc.get("on_screen_text") or sc.get("text") or "").strip(),
            "visual_prompt": str(sc.get("visual_prompt") or sc.get("image") or "").strip(),
        })
    if not clean:
        die("مفيش مشاهد صالحة في رد الموديل. جرّب تاني.")

    voiceover = str(data.get("voiceover") or "").strip()
    if not voiceover:
        voiceover = " ".join(s["narration"] for s in clean if s["narration"])

    tags = data.get("hashtags") or []
    if isinstance(tags, str):
        tags = re.findall(r"#?[\w\u0600-\u06FF]+", tags)
    tags = [t if t.startswith("#") else "#" + t for t in tags if str(t).strip()]

    return {
        "title": str(data.get("title") or data.get("عنوان") or "").strip(),
        "hook": str(data.get("hook") or "").strip(),
        "scenes": clean,
        "voiceover": voiceover,
        "caption": str(data.get("caption") or "").strip(),
        "hashtags": tags[:10],
        "meta": {"requested_seconds": seconds, "scene_count": len(clean)},
    }


SYSTEM = (
    "أنت كاتب إعلانات محترف بيشتغل في مصر. بتكتب بالمصري البسيط اللي الناس بتتكلمه، "
    "مش بالفصحى الجافة. بتفهم في الدعاية لشركات العزل الحرارى والمائى وأعمال المقاولات. "
    "ردّك لازم يكون JSON صحيح بس، من غير أي كلام قبله أو بعده."
)


def build_prompt(idea: str, seconds: int, tone: str, scenes: int) -> str:
    return f"""اكتب سكربت فيديو إعلاني مدته {seconds} ثانية عن: «{idea}»
النبرة: {tone}
عدد المشاهد: {scenes}

القواعد:
- الهوك (أول 3 ثواني) لازم يوقّف الناس عن التمرير.
- كل مشهد له جملة تعليق واحدة قصيرة سهلة النطق (10-18 كلمة).
- on_screen_text نص قصير جدًا يظهر على الشاشة (3-6 كلمات) ومختلف عن التعليق.
- visual_prompt وصف بالإنجليزي لصورة المشهد، مناسب لتوليد صورة أو لاختيار صورة من شغلنا.
- الكابشن كلام فيسبوك جاهز للنشر مع سؤال للناس في الآخر.
- الهاشتاجات بالعربي والإنجليزي.

رجّع JSON بالشكل ده بالظبط:
{{
  "title": "عنوان الفيديو",
  "hook": "أول جملة",
  "scenes": [
    {{"no": 1, "seconds": 4, "narration": "التعليق الصوتي للمشهد",
      "on_screen_text": "نص على الشاشة", "visual_prompt": "english visual description"}}
  ],
  "voiceover": "كل التعليق الصوتي متواصل",
  "caption": "كابشن فيسبوك كامل",
  "hashtags": ["#عزل_اسطح", "#insulation"]
}}"""


def main() -> None:
    p = argparse.ArgumentParser(description="كتابة سكربت فيديو كامل من فكرة واحدة.")
    p.add_argument("--idea", required=True, help="فكرة الفيديو")
    p.add_argument("--out", required=True, help="مسار ملف الـ JSON الناتج")
    p.add_argument("--model", default="qwen2.5:7b", help="موديل Ollama")
    p.add_argument("--seconds", type=int, default=45, help="مدة الفيديو بالثواني")
    p.add_argument("--scenes", type=int, default=0, help="عدد المشاهد (0 = تلقائي)")
    p.add_argument("--tone", default="مصري بسيط ومقنع", help="نبرة الكلام")
    a = p.parse_args()

    scenes = a.scenes or max(3, min(8, a.seconds // 6))
    available = ollama_up()
    if available and not any(x.split(":")[0] == a.model.split(":")[0] for x in available):
        print(f"! الموديل «{a.model}» مش في القائمة. المتاح: {', '.join(available) or 'مفيش'}",
              file=sys.stderr)

    print(f"▸ بكتب السكربت بـ {a.model} ... (ممكن ياخد دقيقة)", flush=True)
    raw = ask(a.model, build_prompt(a.idea, a.seconds, a.tone, scenes), SYSTEM)
    data = normalise(parse_json(raw), a.seconds)

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ السكربت جاهز: {out}")
    print(f"  العنوان: {data['title']}")
    print(f"  {len(data['scenes'])} مشاهد، التعليق {len(data['voiceover'])} حرف")


if __name__ == "__main__":
    main()
