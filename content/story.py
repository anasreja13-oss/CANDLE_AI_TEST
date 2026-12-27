"""Detective cases, optical illusions and word puzzles (all written for this project)."""
# (id, title, setup, [(name, statement)], culprit index, explanation)
CASES = [
    ("rain", "النافذة المكسورة", "انكسرت نافذة الجيران مساءً، والمطر الغزير لم يتوقف طوال المساء.",
     [("سامي", "كنت أقرأ في غرفتي."), ("ليلى", "كنت أسقي أزهار الحديقة بالمرش."), ("كريم", "كنت أطبخ العشاء.")],
     1, "لا أحد يسقي الحديقة تحت مطر غزير."),
    ("power", "الكعكة المختفية", "اختفت الكعكة ظهراً، والكهرباء مقطوعة عن الحي كله منذ الصباح.",
     [("عمر", "كنت أشاهد التلفاز."), ("سارة", "كنت أرسم قرب النافذة."), ("يوسف", "كنت نائماً.")],
     0, "التلفاز لا يعمل دون كهرباء."),
    ("book", "الرسالة المسروقة", "اختفت رسالة من مكتبة البيت، وقال واحد من الثلاثة إنه رآها.",
     [("هدى", "رأيتها على الطاولة."), ("مراد", "رأيتها بين الصفحتين 15 و16 من كتاب."), ("نادية", "لم أدخل المكتبة.")],
     1, "الصفحتان 15 و16 وجهان لورقة واحدة."),
    ("dark", "الساعة الضائعة", "ضاعت ساعة ليلاً. الأنوار كلها مطفأة والغرف مظلمة تماماً.",
     [("رنا", "كنت أقرأ رواية ورقية في الظلام."), ("طارق", "كنت أستمع إلى الراديو."), ("منى", "كنت نائمة.")],
     0, "لا يمكن قراءة كتاب عادي في ظلام تام."),
    ("network", "سر الخزنة", "فُتحت الخزنة مساءً، وشبكة الهاتف والإنترنت معطلة في المدينة كلها.",
     [("أنس", "كنت أصلح دراجتي."), ("جاد", "كنت في مكالمة فيديو مع صديقي."), ("لينا", "كنت أرتب ملابسي.")],
     1, "مكالمة الفيديو مستحيلة دون شبكة."),
    ("dog", "حارس الليل", "سُرق المخزن ليلاً. كلب الحراسة ينبح على كل غريب، لكنه لم ينبح.",
     [("البائع، وهو غريب عن الكلب", "لم أقترب من المخزن."), ("البستاني الذي يطعمه", "كنت بعيداً."),
      ("ساعي البريد، وهو غريب عن الكلب", "مررت صباحاً فقط.")],
     1, "الكلب لا ينبح على من يعرفه."),
    ("mud", "آثار الحديقة", "الطريق الوحيد إلى البيت حديقة موحلة، والسارق دخل ماشياً قبل دقائق.",
     [("وليد وحذاؤه نظيف", "جلست هنا منذ ساعات."), ("فؤاد وحذاؤه ملطخ بطين طري", "لم أخرج اليوم أبداً."),
      ("سلمى وحذاؤها نظيف", "كنت في المطبخ.")],
     1, "الطين الطري يكذّب قوله إنه لم يخرج."),
]
# (word, hint)
WORDS = [("قمر", "ينير ليلك ولا نار فيه"), ("نحلة", "تصنع شيئاً حلواً"), ("مظلة", "نفتحها حين تمطر"),
         ("مرآة", "تريك وجهك"), ("مفتاح", "يفتح الأبواب"), ("بركان", "جبل يغضب فيقذف النار"),
         ("جمل", "سفينة الصحراء"), ("شمعة", "تذوب لتضيء لغيرها"), ("مقص", "له شفرتان ولا يقطع وحده"),
         ("بوصلة", "تدلك على الشمال"), ("ساعة", "لها عقارب ولا تلدغ"), ("أخطبوط", "له ثماني أذرع"),
         ("زرافة", "أطول الحيوانات عنقاً"), ("مجهر", "يريك ما لا تراه العين"), ("هرم", "بناه المصريون القدماء"),
         ("نظارة", "تساعد العين على الرؤية"), ("طاحونة", "تدور لتصنع الدقيق"), ("إسفنج", "يشرب الماء بلا فم"),
         ("منارة", "ترشد السفن ليلاً"), ("خفاش", "حيوان ثديي يطير"), ("ثلاجة", "شتاء صغير في المطبخ"),
         ("قطار", "يمشي على طريق من حديد"), ("مغناطيس", "يجذب الحديد"), ("فراشة", "كانت يرقة ثم طارت")]
ILLUSIONS = {
    "troxler": ("سأجعل الدوائر تختفي أمامك! ثبت عينك على النقطة", "الدوائر تلاشت من نظرك",
                "دماغك يتجاهل ما لا يتغير في طرف الرؤية", 18),
    "blindness": ("انظر إلى المركز: هل ستختفي النقاط الصفراء؟", "اختفت من نظرك وهي موجودة",
                  "الحركة حولها تجعل الدماغ يحذفها أحياناً", 18),
    "afterimage": ("حدق في النقطة وسط الشكل ولا تحرك عينيك", "ظهر لون لم يكن موجوداً",
                   "العين المتعبة من لون ترى لونه المكمل", 15),
}


def case_challenge(case):
    cid, title, setup, suspects, culprit, why = case
    names = [n for n, _ in suspects]
    return {"question": f"من الكاذب في قضية {title}؟", "items": [], "answer": names[culprit], "options": names,
            "explanation": why, "data": {"case": cid, "title": title, "setup": setup,
                                         "suspects": [list(s) for s in suspects], "culprit": culprit}}


def case(rng, level):
    cid, title, setup, suspects, culprit, why = rng.choice(CASES)
    mixed = rng.sample(suspects, len(suspects))  # the liar must not sit in a predictable place
    return case_challenge((cid, title, setup, mixed, mixed.index(suspects[culprit]), why))


def word(rng, level):
    target = 3 if level == 1 else 4 if level == 2 else 5 if level == 3 else 6
    best = min(abs(len(w) - target) for w, _ in WORDS)
    answer, hint = rng.choice([p for p in WORDS if abs(len(p[0]) - target) <= best + 1])
    hidden = max(1, len(answer) - (2 if level < 3 else 1))
    masked = set(rng.sample(range(len(answer)), hidden))
    items = ["؟" if i in masked else c for i, c in enumerate(answer)]
    others = sorted((w for w, _ in WORDS if w != answer), key=lambda w: (abs(len(w) - len(answer)), rng.random()))
    options = [answer, *others[:2]]
    rng.shuffle(options)
    return {"question": f"خمّن الكلمة: {hint}", "items": items, "answer": answer, "options": options,
            "explanation": "", "data": {"word": answer}}


def _illusion(kind):
    def build(rng, level):
        question, answer, why, seconds = ILLUSIONS[kind]
        return {"question": question, "items": [], "answer": answer, "options": [answer, "لا", "ربما"],
                "explanation": why, "data": {"illusion": kind, "seconds": seconds, "variant": rng.randrange(10**6)}}
    return build


BUILDERS = {"case": case, "word": word, **{k: _illusion(k) for k in ILLUSIONS}}
