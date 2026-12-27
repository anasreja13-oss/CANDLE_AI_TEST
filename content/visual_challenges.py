"""Generated formats. Every answer follows from the data, so it can be re-checked."""
COLORS = {"أحمر": (230, 57, 70), "أزرق": (46, 120, 230), "أخضر": (40, 170, 90),
          "أصفر": (250, 200, 30), "بنفسجي": (150, 80, 200), "برتقالي": (245, 130, 40)}
from .story import BUILDERS as STORY
from .story import ILLUSIONS
from .arena import SECONDS, arena

SHAPES = {"circle": "دائرة", "square": "مربع", "triangle": "مثلث", "star": "نجمة",
          "diamond": "معين", "heart": "قلب"}

FEMININE = {"أحمر": "حمراء", "أزرق": "زرقاء", "أخضر": "خضراء", "أصفر": "صفراء", "بنفسجي": "بنفسجية",
            "برتقالي": "برتقالية"}


def shape_name(item):
    shape, color = item
    if shape in ("circle", "star"):  # feminine nouns take feminine colour adjectives
        color = FEMININE[color]
    return f"{SHAPES[shape]} {color}"


def _pack(rng, question, answer, wrong, explanation, data):
    options = [answer, *wrong]
    rng.shuffle(options)
    return {"question": question, "items": [], "answer": answer, "options": options,
            "explanation": explanation, "data": data}


def _cells(rng, cells, answer):
    return [f"رقم {c}" for c in rng.sample([c for c in range(1, cells + 1) if c != answer], 2)]


def _items(rng, count):
    pool = [(s, c) for s in SHAPES for c in COLORS]
    return [list(i) for i in rng.sample(pool, count)]


def stroop(rng, level):
    names = list(COLORS)[:min(6, 3 + level // 2)]
    words = [rng.choice(names) for _ in range(level + 1)]
    inks = [rng.choice([n for n in names if n != w]) for w in words]
    ask = rng.randrange(len(words))
    answer = inks[ask]
    return _pack(rng, f"ما لون حبر الكلمة رقم {ask + 1}؟ لا تقرأ الكلمة!", answer,
                 rng.sample([n for n in names if n != answer], 2), "المطلوب لون الحبر لا معنى الكلمة",
                 {"words": words, "inks": inks, "ask": ask})


def math_challenge(rng, level):
    numbers = [rng.randint(2, 6 + level * 4) for _ in range(level + 2)]
    signs = [rng.choice("+-") for _ in numbers[1:]]
    total = numbers[0]
    text = str(numbers[0])
    for i, n in enumerate(numbers[1:]):
        if signs[i] == "-" and total < n:  # negative results render badly in right-to-left text
            signs[i] = "+"
        total += n if signs[i] == "+" else -n
        text += f" {signs[i]} {n}"
    down = rng.randint(1, 3)
    wrong = [str(total + rng.randint(1, 3)), str(total - down if total >= down else total + 3 + down)]
    return _pack(rng, "احسب ذهنياً قبل انتهاء الوقت", str(total), wrong, "",
                 {"numbers": numbers, "signs": signs, "expression": text})


def faces(rng, level):
    rows, cols = [(3, 3), (4, 3), (4, 4), (5, 4), (5, 5)][level - 1]
    odd = rng.randint(1, rows * cols)
    feature = rng.choice(["mouth", "eyes"] if level < 4 else ["brows", "eyes"])
    return _pack(rng, "أي وجه يختلف عن البقية؟", f"رقم {odd}", _cells(rng, rows * cols, odd),
                 {"mouth": "فمه مختلف", "eyes": "إحدى عينيه مغمضة", "brows": "له حاجبان"}[feature],
                 {"rows": rows, "cols": cols, "odd": odd, "feature": feature})


def diff(rng, level):
    count = [4, 6, 8, 9, 12][level - 1]
    left = _items(rng, count)
    right = [list(i) for i in left]
    cell = rng.randint(1, count)
    shape, color = right[cell - 1]
    if level < 4:
        color = rng.choice([c for c in COLORS if c != color])
    else:
        shape = rng.choice([s for s in SHAPES if s != shape])
    right[cell - 1] = [shape, color]
    return _pack(rng, "في أي رقم يختلف الإطاران؟", f"رقم {cell}", _cells(rng, count, cell),
                 "قارن الخانة نفسها في الإطارين", {"left": left, "right": right, "cell": cell})


def sequence(rng, level):
    items = _items(rng, level + 2)
    position = rng.randrange(len(items))
    answer = shape_name(items[position])
    wrong = rng.sample([shape_name(i) for i in items if shape_name(i) != answer], 2)
    return _pack(rng, f"ما الذي كان في المرتبة رقم {position + 1}؟", answer, wrong, "",
                 {"memorize": items, "position": position, "seconds": 3 + level})


def vanish(rng, level):
    items = _items(rng, level + 3)
    gone = rng.randrange(len(items))
    answer = shape_name(items[gone])
    after = items[:gone] + items[gone + 1:]
    rng.shuffle(after)
    wrong = rng.sample([shape_name(i) for i in after], 2)
    return _pack(rng, "ما الشكل الذي اختفى؟", answer, wrong, "",
                 {"memorize": items, "after": after, "seconds": 3 + level})


BUILDERS = {"stroop": stroop, "math": math_challenge, "faces": faces, "diff": diff,
            "sequence": sequence, "vanish": vanish, **STORY, "arena": arena}


def check(challenge):
    """Recompute the answer from the data alone."""
    kind, data, answer = challenge["type"], challenge["data"], challenge["answer"]
    if kind == "arena":
        expected = "تم"
        valid = data["arena"] in SECONDS and {r["level"] for r in data["rounds"]} == {0, 1, 2, 3}
    elif kind == "case":
        expected, valid = data["suspects"][data["culprit"]][0], len(data["suspects"]) == 3
    elif kind == "word":
        expected = data["word"]
        valid = len(challenge["items"]) == len(expected) and all(i in ("؟", c) for i, c in zip(challenge["items"], expected))
    elif kind in STORY:
        expected, valid = ILLUSIONS[kind][1], data["illusion"] == kind
    elif kind == "stroop":
        expected = data["inks"][data["ask"]]
        valid = all(w != i for w, i in zip(data["words"], data["inks"]))
    elif kind == "math":
        total = data["numbers"][0]
        for sign, n in zip(data["signs"], data["numbers"][1:]):
            total += n if sign == "+" else -n
        expected, valid = str(total), True
    elif kind == "faces":
        expected, valid = f"رقم {data['odd']}", 1 <= data["odd"] <= data["rows"] * data["cols"]
    elif kind == "diff":
        changed = [i + 1 for i, (a, b) in enumerate(zip(data["left"], data["right"])) if a != b]
        expected, valid = f"رقم {data['cell']}", changed == [data["cell"]]
    elif kind == "sequence":
        expected, valid = shape_name(data["memorize"][data["position"]]), True
    else:
        missing = [i for i in data["memorize"] if i not in data["after"]]
        valid = len(missing) == 1
        expected = shape_name(missing[0]) if valid else None
    return [] if valid and expected == answer else [f"{kind}: answer does not follow from the data"]
