"""Four-level viewer challenges. Topics come from Gemini, with local ones as fallback.
Only screen-only, harmless modes exist, so a generated topic cannot ask for anything risky."""
import random

LEVELS = [("المستوى السهل", "green"), ("المستوى المتوسط", "orange"), ("المستوى الصعب", "red"), ("المستوى المستحيل", "purple")]
# Seconds of every part, level by level: the step between levels is meant to be obvious.
SECONDS = {"hold": [15, 30, 45, 60], "jokes": [8, 8, 8, 8], "cups": [8, 9, 11, 13], "count": [8, 9, 10, 11],
           "opposite": [12, 14, 16, 18], "colors": [12, 14, 16, 18]}
PARTS = {"hold": 1, "jokes": 2, "cups": 3, "count": 3, "opposite": 3, "colors": 3}
CUPS, SWAPS = [3, 3, 4, 5], [4, 8, 13, 20]
BALLS = [(5, 7), (11, 14), (18, 22), (27, 33)]
WORD_SECONDS = [1.6, 1.1, 0.8, 0.55]
RULES = {"hold": "لا ترمش", "jokes": "لا تضحك", "cups": "تابع الكرة", "count": "عُدّ الكرات",
         "opposite": "قل عكس الاتجاه", "colors": "قل لون الحبر"}
TITLES = {"hold": "أتحداك ألا ترمش", "jokes": "أتحداك ألا تضحك", "cups": "أين اختبأت الكرة؟",
          "count": "هل تستطيع عدّها كلها؟", "opposite": "تحدي العكس", "colors": "عقلك سيتلخبط"}
JOKES = ["معلم: لماذا تأخرت؟ تلميذ: بسبب اللافتة! مكتوب عليها: مدرسة، تمهل.",
         "قال الأب: لماذا دفترك نظيف؟ قال: لأني أحافظ عليه من الكتابة.",
         "سأل الطبيب: هل تنام جيداً؟ قال: في العمل ممتاز.",
         "قال لصديقه: ساعتي لا تخطئ أبداً. كم الساعة؟ قال: لحظة أسأل أحداً.",
         "سأل المدير: أين كنت؟ قال: كنت أبحث عن عذر مقنع.",
         "قالت الأم: من أكل الحلوى؟ قال: لا أدري، لكنها كانت لذيذة.",
         "اشترى منبهاً جديداً، ثم ضبطه على وقت استيقاظه من العطلة.",
         "قال المعلم: أعطني جملة فيها أمل. قال: أمل جارتنا."]


def build_topic(rng, mode, title, jokes=None, uid=None):
    rounds = []
    for level in range(4):
        for part in range(PARTS[mode]):
            item = {"level": level, "seconds": SECONDS[mode][level]}
            if mode == "jokes":
                item["text"] = (jokes or JOKES)[len(rounds)]
            elif mode == "cups":
                cups = CUPS[level]
                item.update(cups=cups, start=rng.randrange(cups),
                            swaps=[rng.sample(range(cups), 2) for _ in range(SWAPS[level] + part)])
                position = item["start"]
                for a, b in item["swaps"]:
                    position = b if position == a else a if position == b else position
                item["answer"] = position
            elif mode == "count":
                item["answer"] = rng.randint(*BALLS[level])
                item["decoys"] = [0, 0, 10, 18][level]  # red balls that must not be counted
            elif mode in ("opposite", "colors"):
                names = ["يمين", "يسار", "فوق", "تحت"] if mode == "opposite" else ["أحمر", "أزرق", "أخضر", "أصفر"]
                item["words"] = [rng.choice(names) for _ in range(round(SECONDS[mode][level] / WORD_SECONDS[level]))]
                item["inks"] = [rng.choice([n for n in names if n != w]) for w in item["words"]]
            rounds.append(item)
    return {"question": title, "items": [], "answer": "تم", "options": ["تم", "لا", "ربما"], "explanation": "",
            "data": {"arena": mode, "rule": RULES[mode], "rounds": rounds, "uid": uid or f"{mode}-{rng.randrange(10**9)}"}}


def arena(rng, level):
    mode = rng.choice(sorted(SECONDS))
    return build_topic(rng, mode, TITLES[mode])


UNITS = ["", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة", "أحد عشر",
         "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر", "ستة عشر", "سبعة عشر", "ثمانية عشر", "تسعة عشر"]


def number_words(n):
    """1..99 written out, so the voice does not guess how to read digits."""
    if n < 20:
        return UNITS[n]
    tens = ["عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون"][n // 10 - 2]
    return f"{UNITS[n % 10]} و{tens}" if n % 10 else tens


def scenes(challenge):
    """Kinetic text cards, coloured countdown, four levels, comment call, as in the reference video."""
    data = challenge["data"]
    mode, rule = data["arena"], data["rule"]
    out = []

    def add(kind, say="", **extra):
        out.append({"kind": kind, "narration": say, "anim": True, "challenge": challenge, "number": 1, "total": 1, **extra})

    def card(text, color="dark", face=None, say=None):
        add("card", text if say is None else say, text=text, color=color, face=face)

    def countdown():
        add("countdown", "", seconds=3)

    card(challenge["question"], "red", "👀")
    card("4 مستويات", "pink", "🏆", say="أربعة مستويات")
    for name, color in zip(("سهل", "متوسط", "صعب", "مستحيل"), ("green", "orange", "red", "purple")):
        card(name, color)
    card("قبل أن نبدأ", "blue")
    add("subscribe", "اشترك في قناة شمعة")
    countdown()
    card("هل أنت مستعد؟", "yellow")
    if mode == "hold":
        card("ارمش عدة مرات\nوتوقف إن شعرت بانزعاج", "dark", "🤨")
    card("ركز", "red")
    praise = [("تهانينا", "🥳"), ("أنت قوي جداً", "💪"), ("لا أصدق!", "🤯"), ("أنت أسطورة", "👑")]
    for level, (name, color) in enumerate(LEVELS):
        card(name, color)
        countdown()
        parts = [i for i, r in enumerate(data["rounds"]) if r["level"] == level]
        for n, i in enumerate(parts):
            if n:
                card("الجولة التالية", "blue")
            add("stage", "", seconds=data["rounds"][i]["seconds"], round=i)
            if mode in ("cups", "count"):
                answer = data["rounds"][i]["answer"]
                said = f"الكأس رقم {answer + 1}" if mode == "cups" else f"العدد {answer}"
                spoken = f"الكأس رقم {number_words(answer + 1)}" if mode == "cups" else f"العدد {number_words(answer)}"
                add("answer", spoken, round=i, text=said)
        card(praise[level][0], "dark", praise[level][1])
    add("outro_card", "إذا خسرت اكتب تفاحة حمراء، وإذا فزت اكتب تفاحة خضراء")
    return out
