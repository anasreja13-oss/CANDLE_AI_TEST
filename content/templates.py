"""The five templates. `long` caps the questions of a long video where formats are few."""
TEMPLATES = {
    "riddles": {"name": "ألغاز الذكاء المتدرجة", "audio": "riddle", "rules": "تحديات متنوعة تزداد صعوبة",
                "kinds": ("riddle", "stroop", "faces", "sequence", "numbers", "diff", "vanish", "math", "cipher")},
    "detective": {"name": "الألغاز البوليسية", "audio": "cipher", "rules": "استمع للمشتبه بهم وابحث عن الكاذب",
                  "kinds": ("case",), "long": 3},
    "knowledge": {"name": "المعلومات العامة", "audio": "quiz", "rules": "أسئلة تزداد صعوبة",
                  "kinds": ("quiz", "odd_one")},
    "challenges": {"name": "تحديات غريبة وممتعة", "audio": "numbers", "rules": "اتبع التعليمات ولا تبعد عينيك",
                   "kinds": ("arena",), "long": 1},
    "words": {"name": "خمّن الكلمة", "audio": "odd_one", "rules": "اقرأ التلميح واكتشف الكلمة المخفية",
              "kinds": ("word",)},
}
TEMPLATE_OF = {kind: name for name, t in TEMPLATES.items() for kind in t["kinds"]}
TEMPLATE_OF.update(dict.fromkeys(("troxler", "blindness", "afterimage"), "challenges"))  # kept, not scheduled
# Formats that may appear more than once in a video, always with a different question.
REPEATABLE = ("riddle", "quiz", "case", "word", "arena")
LEVELLED = ("stroop", "math", "faces", "diff", "sequence", "vanish", "word")
LEVEL_NAMES = ["سهل", "متوسط", "صعب", "صعب جداً", "خبير"]
