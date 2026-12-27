"""Four-level viewer challenges. Topics come from Gemini, with local ones as fallback.
Only screen-only, harmless modes exist, so a generated topic cannot ask for anything risky."""
import random

LEVELS = [("المستوى السهل", "green"), ("المستوى المتوسط", "orange"), ("المستوى الصعب", "red"), ("المستوى المستحيل", "purple")]
SECONDS = {"hold": [5, 10, 20, 30], "jokes": [7, 8, 9, 10], "cups": [6, 8, 10, 12], "count": [5, 6, 7, 8],
           "opposite": [6, 8, 10, 12], "colors": [6, 8, 10, 12]}
RULES = {"hold": "لا ترمش", "jokes": "لا تضحك", "cups": "تابع الكرة", "count": "عُدّ الكرات",
         "opposite": "قل عكس الاتجاه", "colors": "قل لون الحبر"}
TITLES = {"hold": "أتحداك ألا ترمش", "jokes": "أتحداك ألا تضحك", "cups": "أين اختبأت الكرة؟",
          "count": "هل تستطيع عدّها كلها؟", "opposite": "تحدي العكس", "colors": "عقلك سيتلخبط"}
JOKES = ["معلم: لماذا تأخرت؟ تلميذ: بسبب اللافتة! مكتوب عليها: مدرسة، تمهل.",
         "قال الأب: لماذا دفترك نظيف؟ قال: لأني أحافظ عليه من الكتابة.",
         "سأل الطبيب: هل تنام جيداً؟ قال: في العمل ممتاز.",
         "قال لصديقه: ساعتي لا تخطئ أبداً. كم الساعة؟ قال: لحظة أسأل أحداً."]


def build_topic(rng, mode, title, jokes=None, uid=None):
    rounds = []
    for level, seconds in enumerate(SECONDS[mode]):
        item = {"seconds": seconds}
        if mode == "jokes":
            item["text"] = (jokes or JOKES)[level]
        elif mode == "cups":
            item.update(start=rng.randrange(3), swaps=[rng.sample(range(3), 2) for _ in range(3 + 3 * level)])
            position = item["start"]
            for a, b in item["swaps"]:
                position = b if position == a else a if position == b else position
            item["answer"] = position
        elif mode == "count":
            item["answer"] = rng.randint(5 + 3 * level, 7 + 4 * level)
        elif mode in ("opposite", "colors"):
            names = ["يمين", "يسار", "فوق", "تحت"] if mode == "opposite" else ["أحمر", "أزرق", "أخضر", "أصفر"]
            item["words"] = [rng.choice(names) for _ in range(4 + 3 * level)]
            item["inks"] = [rng.choice([n for n in names if n != w]) for w in item["words"]]
        rounds.append(item)
    return {"question": title, "items": [], "answer": "تم", "options": ["تم", "لا", "ربما"], "explanation": "",
            "data": {"arena": mode, "rule": RULES[mode], "rounds": rounds, "uid": uid or f"{mode}-{rng.randrange(10**9)}"}}


def arena(rng, level):
    mode = rng.choice(sorted(SECONDS))
    return build_topic(rng, mode, TITLES[mode])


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
    card("4 مستويات", "pink", "🏆")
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
    for i, (name, color) in enumerate(LEVELS):
        card(name, color)
        countdown()
        add("stage", "", seconds=data["rounds"][i]["seconds"], round=i)
        if mode in ("cups", "count"):
            answer = data["rounds"][i]["answer"]
            said = f"الكأس رقم {answer + 1}" if mode == "cups" else f"العدد {answer}"
            add("answer", said, round=i, text=said)
        card(praise[i][0], "dark", praise[i][1])
    add("outro_card", "إذا خسرت اكتب تفاحة حمراء، وإذا فزت اكتب تفاحة خضراء")
    return out
