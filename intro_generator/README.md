# مولّد المقدمة
سكربت مستقل يستدعيه `core/pipeline.py` لكل فيديو.

```
python -m intro_generator.challenge_intro_generator request.json output_folder
```
مثال `request.json`:
```json
{"template": "memory", "kind": "sequence", "title": "تحدي الذاكرة", "hook": "احفظ الترتيب جيداً!",
 "rules": "احفظ ما تراه قبل أن يختفي", "level": null, "seed": "demo", "width": 1080, "height": 1920,
 "fps": 24, "duration_seconds": 6, "style": "auto"}
```
المخرجات: `video` و`duration` و`style` و`narration` و`voice_engine`.
لكل قالب 3 أساليب في `intro_templates.py`. المدة بين 5 و10 ثوانٍ.
المشاهد والصوت والتصيير مجموعة في ملف واحد لصغر حجمها.
