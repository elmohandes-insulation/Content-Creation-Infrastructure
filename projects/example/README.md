# مثال مشروع

ده مجلد مثال عشان تشوف شكل المشروع من جوه قبل ما تعمل واحد بنفسك.

مجلدات المشاريع الحقيقية مش بترفع على GitHub (شوف `.gitignore`) لأنها فيها صور وفيديوهات
كبيرة. اللي بيترفع هو السكربتات والقوالب بس.

## إزاي تعمل مشروع

```bash
python main.py video --idea "عزل أسطح قبل الشتا" --name ads/roof
```

## إزاي تعيد تركيب فيديو بعد ما تغيّر صورة

```bash
python main.py video --script projects/ads/roof/script.json --name ads/roof-v2
# أو أسرع، من غير إعادة توليد السكربت والصوت:
python Video_Automation/assemble_video.py --project projects/ads/roof
```
