# 🎬 Video_Automation — الفيديو

## الأدوات

| الأداة | بتعمل إيه | الترخيص | الرابط |
|---|---|---|---|
| FFmpeg | المحرك الأساسي للفيديو والصوت | LGPL-2.1 أو GPL-2.0 | https://github.com/FFmpeg/FFmpeg |
| MoviePy | مونتاج بالكود (تعديلات متقدمة) | MIT | https://github.com/Zulko/moviepy |

## الملفات

| الملف | بيعمل إيه |
|---|---|
| `assemble_video.py` | يركّب الصور + الصوت + الترجمة في فيديو واحد |
| `burn_subtitles.py` | يحرق ترجمة على فيديو موجود |
| `vertical_export.py` | يحوّل الأفقي لعمودي 9:16 بخلفية مموّهة |
| `edit_with_moviepy.py` | لوجو، تسريع، قص — تعديلات متقدمة |

## إزاي التركيب بيشتغل

1. كل صورة بتتحول لمقطع بمدة محسوبة من الصوت
2. كل مقطع بياخد حركة زوم بطيئة (Ken Burns) — عشان الصورة الثابتة متبقاش ميّتة
3. المقاطع بتتوصل بانتقال `fade` بينها
4. الصوت بيتحط فوق
5. الترجمة بتتحرق بـ libass (بيوصّل الحروف العربية صح)
6. الفيديو بيطلع H.264 — يشتغل على فيسبوك ويوتيوب وواتساب من غير مشاكل

## الأوامر

```bash
# التركيب (بيقرأ project.json من مجلد المشروع)
python Video_Automation/assemble_video.py --project projects/ads/roof

# ترجمة على فيديو موجود
python Video_Automation/burn_subtitles.py --video final.mp4 --srt voice.srt

# نسخة عمودية
python Video_Automation/vertical_export.py --video final.mp4

# تعديلات MoviePy
python Video_Automation/edit_with_moviepy.py --video final.mp4 --logo logo.png --speed 1.1
```

## خيارات التركيب

| الخيار | بيعمل إيه | الافتراضي |
|---|---|---|
| `--transition fade` | نوع الانتقال (`wipeleft`, `slideup`, `none`) | `fade` |
| `--transition-seconds 0.5` | مدة الانتقال | 0.5 |
| `--no-zoom` | بدون حركة زوم | الزوم مفعّل |
| `--crf 20` | الجودة (أقل = أحسن وأكبر) | 20 |

## حدود حقيقية

- الحركة اللي هنا **زوم وانتقالات بس**. مفيش توليد فيديو بالذكاء الاصطناعي —
  المقاطع المتحركة الحقيقية بتتعمل في برنامج تاني والمستودع بيركّبها.
- التركيب بياخد وقت قد مدة الفيديو تقريبًا (دقيقة فيديو = دقيقة تركيب تقريبًا).
- الملفات المؤقتة بتتحفظ في `.build/` جوه المشروع — تقدر تمسحها بأمان.
