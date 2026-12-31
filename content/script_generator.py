"""Turns challenges into scenes and YouTube metadata."""
import random

from content import arena

from .templates import LEVEL_NAMES, TEMPLATE_OF, TEMPLATES

STYLE = {
    "numbers": {"name": "تحدي الأرقام", "hook": ["هل عقلك أسرع من الآلة؟", "لغز أرقام لا يحله المتسرعون!"],
                "reveal": "العدد الصحيح هو", "cta": "اكتب في التعليقات: كم ثانية احتجت؟"},
    "riddle": {"name": "لغز الشمعة", "hook": ["أشعل شمعة تفكيرك!", "لغز قديم، فهل تعرف حله؟"],
               "reveal": "الحل هو", "cta": "اكتب لغزاً تتحدى به الآخرين في التعليقات"},
    "quiz": {"name": "سؤال الأذكياء", "hook": ["اختبر معلوماتك الآن!", "سؤال يكشف قوة ثقافتك!"],
             "reveal": "الإجابة الصحيحة هي", "cta": "كم إجابة صحيحة حققت؟ شاركنا نتيجتك"},
    "odd_one": {"name": "من المختلف؟", "hook": ["واحد فقط لا ينتمي إلى المجموعة!", "دقق جيداً، هناك دخيل!"],
                "reveal": "المختلف هو", "cta": "هل اكتشفته قبل انتهاء الوقت؟ أخبرنا"},
    "cipher": {"name": "شفرة الآلة", "hook": ["تحدي الذكاء الاصطناعي: فك الشفرة!", "الآلة أخفت كلمة، فهل تكشفها؟"],
               "reveal": "الكلمة السرية هي", "cta": "اكتب كلمة مشفرة بالطريقة نفسها في التعليقات"},
    "stroop": {"name": "تحدي التركيز", "hook": ["عينك تقرأ وعقلك يتلعثم!", "هل تستطيع تجاهل الكلمة؟"],
           "reveal": "اللون الصحيح هو", "cta": "هل خدعتك الكلمة؟ أخبرنا"},
    "math": {"name": "تحدي الحساب السريع", "hook": ["بدون آلة حاسبة!", "سرعة وتركيز فقط!"],
           "reveal": "الناتج هو", "cta": "اكتب نتيجتك في التعليقات"},
    "faces": {"name": "قوة الملاحظة", "hook": ["وجه واحد ليس مثل الباقي!", "عين الصقر وحدها تراه!"],
           "reveal": "الوجه المختلف", "cta": "هل وجدته في الوقت؟ أخبرنا"},
    "diff": {"name": "ابحث عن الاختلاف", "hook": ["إطاران متشابهان، إلا في خانة واحدة!", "دقق جيداً!"],
           "reveal": "الاختلاف في الخانة", "cta": "كم ثانية احتجت؟"},
    "sequence": {"name": "تحدي الذاكرة", "hook": ["احفظ الترتيب جيداً!", "ذاكرتك تحت الاختبار!"],
           "reveal": "الإجابة هي", "cta": "هل تذكرت؟ شاركنا"},
    "vanish": {"name": "ماذا اختفى؟", "hook": ["احفظ كل الأشكال!", "شكل واحد سيختفي!"],
           "reveal": "الذي اختفى هو", "cta": "هل لاحظت؟ شاركنا"},
}


for _kind, _name, _hook, _reveal, _cta in (
        ("arena", "تحدي شمعة", "هل تستطيع الفوز؟", "انتهى", "تفاحة خضراء أم حمراء؟"),
        ("case", "الألغاز البوليسية", "جريمة وثلاثة مشتبه بهم، واحد منهم يكذب!", "الكاذب هو", "هل كشفته؟ أخبرنا"),
        ("word", "خمّن الكلمة", "حروف مخفية وتلميح واحد!", "الكلمة هي", "كم كلمة عرفت؟"),
        ("troxler", "تحديات غريبة", "سأجعل الأشياء تختفي أمامك!", "ما حدث", "هل نجحت الخدعة معك؟ أخبرنا"),
        ("blindness", "تحديات غريبة", "عينك ستخدعك الآن!", "ما حدث", "هل نجحت الخدعة معك؟ أخبرنا"),
        ("afterimage", "تحديات غريبة", "سترى لوناً غير موجود!", "ما حدث", "هل نجحت الخدعة معك؟ أخبرنا")):
    STYLE[_kind] = {"name": _name, "hook": [_hook], "reveal": _reveal, "cta": _cta}


OPTIONS_FROM_LEVEL = 4


def shows_options(challenge, threshold=OPTIONS_FROM_LEVEL):
    return bool(challenge["level"]) and challenge["level"] >= threshold


def build_scenes(kind, challenges, fmt, think_seconds, options_from=OPTIONS_FROM_LEVEL):
    style = STYLE[kind]
    rng = random.Random(challenges[0]["fingerprint"])
    total = len(challenges)
    scenes = []
    for number, ch in enumerate(challenges, 1):
        if "memorize" in ch["data"]:
            scenes.append({"kind": "memorize", "narration": "احفظ ما تراه جيداً.", "seconds": ch["data"]["seconds"],
                           "challenge": ch, "number": number, "total": total})
        ch["show_options"] = shows_options(ch, options_from)
        common = {"challenge": ch, "number": number, "total": total}
        if "arena" in ch["data"]:
            own = arena.scenes(ch)  # the arena has its own opening and closing
            if number > 1:  # one opening per video
                own = own[next(i for i, s in enumerate(own) if s.get("text") == "هل أنت مستعد؟") + 1:]
            if number < total:
                own = [s for s in own if s["kind"] != "outro_card"]
            scenes += [{**s, "number": number, "total": total} for s in own]
            continue
        reveal = f"{STYLE[ch['type']]['reveal']}: {ch['answer']}. {ch['explanation']}"
        if "illusion" in ch["data"]:
            scenes.append({"kind": "illusion", "narration": ch["question"], "seconds": ch["data"]["seconds"],
                           "anim": True, **common})
            scenes.append({"kind": "reveal", "narration": f"{ch['answer']}. {ch['explanation']}.", "anim": True, **common})
            continue
        if "suspects" in ch["data"]:
            data = ch["data"]
            scenes.append({"kind": "case", "narration": f"قضية {data['title']}. {data['setup']}", "anim": True, **common})
            for i, (name, words) in enumerate(data["suspects"]):
                scenes.append({"kind": "suspect", "suspect": i, "narration": f"يقول {name}: {words}",
                               "anim": True, **common})
            scenes.append({"kind": "question", "narration": "من الكاذب؟", "anim": True, **common})
            scenes.append({"kind": "countdown", "narration": "", "seconds": think_seconds + 5, "anim": True, **common})
            scenes.append({"kind": "reveal", "narration": reveal, "anim": True, **common})
            continue
        spoken = ch["question"]
        if ch["type"] == "numbers":
            spoken += " " + "، ".join(ch["items"][:-1])
        if ch["type"] == "odd_one" and not ch["show_options"]:
            ch["items"] = list(ch["options"])  # the words themselves are the puzzle
            spoken += " " + "، ".join(ch["items"]) + "."
        elif ch["show_options"] and ch["type"] not in ("faces", "diff"):
            spoken += " الخيارات: " + "، ".join(ch["options"]) + "."
        scenes.append({"kind": "question", "narration": spoken, **common})
        scenes.append({"kind": "countdown", "narration": "", "seconds": think_seconds, **common})
        scenes.append({"kind": "reveal", "narration": reveal, **common})
    closing = style["cta"] + ". ولا تنس الاشتراك في قناة شمعة."
    if all("arena" in c["data"] for c in challenges):
        return scenes
    scenes.append({"kind": "outro", "title": "شمعة", "text": style["cta"], "narration": closing})
    return scenes


def counted(challenges):
    """Arabic number agreement: 3 to 10 take the plural, 11 and up the singular."""
    n = len(challenges)
    one, many = ("تحدياً", "تحديات") if "arena" in challenges[0]["data"] else ("سؤالاً", "أسئلة")
    return f"{n} {many if n <= 10 else one}"


def intro_request(kind, challenges):
    """What the intro generator needs to know about the episode."""
    template = TEMPLATE_OF[kind]
    hook = random.Random(challenges[0]["fingerprint"]).choice(STYLE[kind]["hook"])
    if len(challenges) > 1:
        hook += f" معك {counted(challenges)}."
    level = challenges[0]["level"]
    mixed = len({c["type"] for c in challenges}) > 1
    if mixed:
        hook = f"{counted(challenges)} مختلفة، فهل أنت مستعد؟"
    return {"template": template, "title": TEMPLATES[template]["name"] if mixed else STYLE[kind]["name"], "hook": hook,
            "rules": TEMPLATES[template]["rules"],
            "level": LEVEL_NAMES[level - 1] if level and len(challenges) == 1 else None,
            "seed": challenges[0]["fingerprint"]}


def build_metadata(kind, challenges, fmt, day):
    style = STYLE[kind]
    first = challenges[0]
    if len({c["type"] for c in challenges}) > 1:
        style = {**style, "name": TEMPLATES[TEMPLATE_OF[kind]]["name"], "cta": "كم إجابة صحيحة حققت؟ شاركنا نتيجتك"}
    if len(challenges) > 1:
        title = f"{style['name']}: {counted(challenges)}، كم ستحقق؟ | {day}"
    elif kind == "numbers":
        title = f"{style['name']}: {'، '.join(first['items'])} | هل تعرف؟"
    elif kind == "cipher":
        title = f"{style['name']}: فك الشفرة {' '.join(first['items'])}"
    elif kind == "odd_one":
        title = f"{style['name']} {'، '.join(first['options'])}"
    elif first["level"]:
        title = f"{style['name']} | مستوى {LEVEL_NAMES[first['level'] - 1]} | {day}"
    else:
        title = f"{style['name']}: {first['question']}"
    if fmt == "short":
        title = title[:88] + " #Shorts"
    description = (f"{style['name']} من قناة شمعة.\n{style['cta']}.\n\n"
                   "التعليق الصوتي مولّد آلياً.\n\n"
                   f"#ألغاز #تحدي #ذكاء #شمعة\nرمز الحلقة: SH-{day.replace('-', '')}")
    tags = ["شمعة", "ألغاز", "تحدي", "أسئلة ذكاء", "معلومات", style["name"], "ذكاء اصطناعي"]
    return {"title": title[:100].replace("<", "").replace(">", ""), "description": description, "tags": tags}
