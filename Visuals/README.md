# 🎨 Visuals — الصور والبوسترات

## الأدوات

| الأداة | بتعمل إيه | الترخيص | الرابط |
|---|---|---|---|
| rembg | إزالة خلفية الصورة | MIT | https://github.com/danielgatis/rembg |
| Diffusers | توليد صور من وصف | Apache-2.0 | https://github.com/huggingface/diffusers |
| ComfyUI | واجهة رسومية لتوليد الصور | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI |
| Puppeteer | HTML ← صورة (بديل متقدم) | Apache-2.0 | https://github.com/puppeteer/puppeteer |
| Chrome (بيستخدمه السكربت) | بيصوّر البوسترات | مجاني | https://www.google.com/chrome/ |

## الملفات

| الملف | بيعمل إيه |
|---|---|
| `remove_bg.py` | يشيل خلفية صورة أو مجلد صور |
| `generate_image.py` | يولّد صورة من وصف مكتوب |
| `render_poster.py` | يحوّل قالب HTML لصورة PNG |
| `templates/post.html` | بوست 1080×1350 |
| `templates/poster.html` | ستوري/بوستر 1080×1920 |
| `templates/thumbnail.html` | ثمبنيل يوتيوب 1280×720 |

## ليه البوسترات HTML؟

عشان العربي فيه حروف بتوصل ببعض وبتتكتب من اليمين للشمال. لو استخدمت مكتبات رسم عادية،
الحروف بتطلع مقطّعة. Chrome بيرسم العربي صح 100%، وبيخليك تعدّل التصميم بـ Notepad
بدون أي برنامج تصميم.

## أوامر

```bash
python Visuals/remove_bg.py --in photo.jpg --out cut.png
python Visuals/generate_image.py --prompt "roof insulation, realistic photo" --out bg.png
python Visuals/render_poster.py --template post --title "عزل الأسطح" --out poster.png
```

## توليد الصور — الحقيقة

| الحالة | إيه اللي يحصل |
|---|---|
| عندك كارت شاشة 8 جيجا+ | `generate_image.py` بيشتغل كويس، 10-30 ثانية للصورة |
| معندكش كارت شاشة | هيشتغل على المعالج، 3-8 دقايق للصورة (بطيء جدًا) |
| الأفضل لإعلانات العزل | **صور شغلك الحقيقي** — العميل بيصدّق شغل حقيقي مش صورة مولّدة |

الموديل الافتراضي `black-forest-labs/FLUX.1-schnell` بترخيص Apache-2.0 (مسموح تجاريًا).
الموديل بيتنزّل أول مرة بس (~23 جيجا) — تأكد إن عندك مساحة.

## ComfyUI — لو عايز تظبط الصور بإيدك

```bash
git clone https://github.com/Comfy-Org/ComfyUI
cd ComfyUI && pip install -r requirements.txt
python main.py
```
بعدها افتح `http://127.0.0.1:8188` في المتصفح. ده بديل رسومي لـ `generate_image.py`،
بتستخدمه لما تحب تجرّب وتشوف النتيجة قبل ما تحفظ.
