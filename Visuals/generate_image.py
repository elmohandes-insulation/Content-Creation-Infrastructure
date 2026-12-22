#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_image.py — توليد صورة من وصف مكتوب (Diffusers + FLUX.1-schnell).
=========================================================================

    python Visuals/generate_image.py --prompt "roof insulation, realistic photo" --out bg.png

⚠️ محتاج كارت شاشة (GPU) بحوالي 8-12 جيجا، أو --device cpu (بطيء جدًا: 3-8 دقايق للصورة).
   من غير كارت شاشة استخدم صورك الحقيقية — وده أصلًا أحسن لإعلانات العزل.

الموديل الافتراضي FLUX.1-schnell بترخيص Apache-2.0 (مجاني للاستخدام التجاري).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(description="توليد صورة بالذكاء الاصطناعي.")
    p.add_argument("--prompt", required=True, help="وصف الصورة (بالإنجليزي أدق)")
    p.add_argument("--out", required=True, help="مسار الصورة الناتجة")
    p.add_argument("--model", default="black-forest-labs/FLUX.1-schnell",
                   help="موديل HuggingFace")
    p.add_argument("--steps", type=int, default=4, help="عدد خطوات التوليد")
    p.add_argument("--width", type=int, default=1024)
    p.add_argument("--height", type=int, default=1024)
    p.add_argument("--seed", type=int, default=0, help="0 = عشوائي")
    p.add_argument("--device", default="auto", help="auto / cuda / cpu")
    a = p.parse_args()

    try:
        import torch
        from diffusers import AutoPipelineForText2Image
    except ImportError:
        print("✗ diffusers مش متثبت.\n"
              "   ثبّته:  pip install diffusers torch accelerate transformers\n"
              "   (لو معندكش كارت شاشة، السكربت هيشتغل على المعالج بس هيبقى بطيء)",
              file=sys.stderr)
        raise SystemExit(1)

    device = a.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    if device == "cpu":
        print("! بنشتغل على المعالج — الصورة ممكن تاخد 3-8 دقايق", flush=True)

    print(f"▸ بنولّد الصورة ({a.width}x{a.height}, {device}) ...", flush=True)
    pipe = AutoPipelineForText2Image.from_pretrained(a.model, torch_dtype=dtype)
    pipe = pipe.to(device)

    generator = None
    if a.seed:
        generator = torch.Generator(device=device).manual_seed(a.seed)

    kwargs = dict(prompt=a.prompt, num_inference_steps=a.steps,
                  width=a.width, height=a.height, generator=generator)
    try:
        image = pipe(**kwargs).images[0]
    except TypeError:
        # بعض الموديلات بتقبل guidance_scale وبعضها لأ
        kwargs.pop("width", None)
        kwargs.pop("height", None)
        image = pipe(**kwargs).images[0]

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)
    print(f"✓ الصورة جاهزة: {out}")


if __name__ == "__main__":
    main()
