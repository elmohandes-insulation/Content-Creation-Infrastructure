# 🎙️ Audio — الصوت والتعليق الصوتي

## الأدوات

| الأداة | بتعمل إيه | الترخيص | الرابط |
|---|---|---|---|
| Piper | تحويل النص لكلام عربي | GPL-3.0 | https://github.com/OHF-Voice/piper1-gpl |
| faster-whisper | تفريغ الكلام لنص وترجمة | MIT | https://github.com/SYSTRAN/faster-whisper |
| Whisper (OpenAI) | نفس الفكرة، المكتبة الأصلية | MIT | https://github.com/openai/whisper |
| eSpeak NG | كلام سريع للتجربة | GPL-3.0 | https://github.com/espeak-ng/espeak-ng |

## الملفات

| الملف | بيعمل إيه |
|---|---|
| `tts_piper.py` | نص ← كلام (wav) |
| `voice_cleanup.py` | يشيل الضوضاء ويظبّط المستوى ويقص السكوت |
| `transcribe_whisper.py` | صوت ← نص + ملف ترجمة `.srt` |

## أول مرة: نزّل صوت عربي

```bash
python -m piper.download_voices ar_JO-kareem-medium --data-dir models/piper
```

الأصوات العربية المتاحة:

| الصوت | الحجم | ملاحظة |
|---|---|---|
| `ar_JO-kareem-medium` | ~60 ميجا | الأفضل توازن بين الجودة والسرعة |
| `ar_JO-kareem-low` | ~20 ميجا | أسرع، جودة أقل |
| `ar_JO-clartts-medium` | ~60 ميجا | نبرة مختلفة |

## الأوامر

```bash
python Audio/tts_piper.py --text "الكلام" --out voice.wav
python Audio/tts_piper.py --text-file script.txt --out voice.wav --speed 1.1
python Audio/voice_cleanup.py --in voice.wav --out clean.wav
python Audio/transcribe_whisper.py --input voice.wav --lang ar
```

## موديلات التفريغ

| الموديل | الحجم | ملاحظة |
|---|---|---|
| `small` | ~500 ميجا | الافتراضي، كويس للعربي |
| `medium` | ~1.5 جيجا | أدق، أبطأ |
| `large-v3` | ~3 جيجا | الأدق، محتاج كارت شاشة |

## نصائح على الصوت

- الصوت اللي بيطلع من Piper نظيف جدًا — سيب `--clean` مش لازم إلا لو سجّلت بميكروفون.
- لو بتسجّل صوتك، سجّل في أوضة فيها سجاد وستاير (الصدى أقل) وبعدين `voice_cleanup.py`.
- الترجمة بتطلع من **الصوت** مش من السكربت، فالترجمة بتطابق اللي بيتقال بالظبط.
