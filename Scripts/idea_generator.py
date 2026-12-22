#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
idea_generator.py — بيطلّع لك أفكار فيديوهات جاهزة.
====================================================

    python Scripts/idea_generator.py --topic "عزل أسطح" --count 5
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from script_writer import ask, ollama_up, parse_json, SYSTEM


def main() -> None:
    p = argparse.ArgumentParser(description="توليد أفكار محتوى.")
    p.add_argument("--topic", required=True, help="الموضوع، مثال: عزل أسطح")
    p.add_argument("--count", type=int, default=5, help="عدد الأفكار")
    p.add_argument("--audience", default="أصحاب البيوت والفلل في مصر",
                   help="الجمهور المستهدف")
    p.add_argument("--model", default="qwen2.5:7b")
    p.add_argument("--out", help="احفظ النتيجة في ملف JSON")
    a = p.parse_args()

    ollama_up()
    prompt = f"""اقترح {a.count} أفكار فيديوهات قصيرة (ريلز/تيك توك/فيسبوك) عن: «{a.topic}»
الجمهور: {a.audience}

كل فكرة لازم تكون مختلفة الزاوية عن التانية (مشكلة وحل، قبل وبعد، سؤال شائع، غلط شائع،
مقارنة، قصة عميل). ورجّع JSON:
{{"ideas": [{{"title": "عنوان قصير", "angle": "الزاوية", "hook": "أول جملة تجذب الانتباه",
"why_it_works": "ليه الفكرة دي هتشتغل"}}]}}"""

    raw = ask(a.model, prompt, SYSTEM)
    data = parse_json(raw)
    ideas = data.get("ideas") or data.get("أفكار") or []
    if not ideas:
        raise SystemExit("✗ الموديل مرجّعش أفكار. جرّب تاني.")

    for i, idea in enumerate(ideas, 1):
        print(f"\n{i}. {idea.get('title', '')}")
        if idea.get("angle"):
            print(f"   الزاوية: {idea['angle']}")
        if idea.get("hook"):
            print(f"   الهوك: {idea['hook']}")
        if idea.get("why_it_works"):
            print(f"   ليه هتشتغل: {idea['why_it_works']}")

    if a.out:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n✓ اتحفظت في {out}")


if __name__ == "__main__":
    main()
