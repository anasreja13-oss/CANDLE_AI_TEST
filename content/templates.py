"""The five official templates and the formats each one rotates through."""
TEMPLATES = {
    "riddles": {"name": "ألغاز الذكاء", "kinds": ("riddle", "numbers", "cipher"), "audio": "riddle",
                "rules": "فكّر جيداً ثم اختر الحل قبل انتهاء الوقت"},
    "knowledge": {"name": "المعلومات العامة", "kinds": ("quiz", "odd_one"), "audio": "quiz",
                  "rules": "اختر الإجابة الصحيحة قبل انتهاء الوقت"},
    "challenges": {"name": "تحدي التركيز", "kinds": ("stroop", "math"), "audio": "numbers",
                   "rules": "ركّز على الشاشة وأجب بسرعة"},
    "observation": {"name": "قوة الملاحظة", "kinds": ("faces", "diff"), "audio": "odd_one",
                    "rules": "دقق في كل التفاصيل وابحث عن المختلف"},
    "memory": {"name": "تحدي الذاكرة", "kinds": ("sequence", "vanish"), "audio": "cipher",
               "rules": "احفظ ما تراه قبل أن يختفي"},
}
TEMPLATE_OF = {kind: name for name, t in TEMPLATES.items() for kind in t["kinds"]}
# Formats whose difficulty is computed (level 1..5). Bank questions carry no rating.
LEVELLED = ("stroop", "math", "faces", "diff", "sequence", "vanish")
LEVEL_NAMES = ["سهل", "متوسط", "صعب", "صعب جداً", "خبير"]
