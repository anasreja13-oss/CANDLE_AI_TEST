"""Chooses the format and type of the day and collects unused, verified challenges."""
import random
from datetime import date

from . import challenge_manager, content_validator
from .duplicate_detector import fingerprint
from .templates import REPEATABLE, TEMPLATE_OF, TEMPLATES


def choose_format(settings, day):
    if settings["video_type"] != "auto":
        return settings["video_type"]
    n = settings.get("long_every_n_days", 0)
    return "long" if n and date.fromisoformat(day).toordinal() % n == 0 else "short"


def kind_order(settings, day):
    """Today's template first; inside a template the formats take turns."""
    names = settings["challenge_types"]
    ordinal = date.fromisoformat(day).toordinal()
    start = ordinal % len(names)
    order = []
    for name in names[start:] + names[:start]:
        kinds = TEMPLATES[name]["kinds"]
        first = (ordinal // len(names)) % len(kinds)
        order += kinds[first:] + kinds[:first]
    return order


def level_for(day, index, count):
    """Long videos climb from 1 to 5; a single-question short rotates day by day."""
    if count == 1:
        return date.fromisoformat(day).toordinal() // 5 % 5 + 1
    return 1 + index * 5 // count


def plan(settings, day, kind, count):
    """Candidate kinds for every slot of one video, inside one template."""
    if kind and kind not in TEMPLATES:
        return [[kind]] * count
    if count == 1:
        return [list(TEMPLATES[kind]["kinds"]) if kind else kind_order(settings, day)]
    kinds = list(TEMPLATES[kind]["kinds"])
    return [kinds[i % len(kinds):] + kinds[:i % len(kinds)] for i in range(count)]


def generate(settings, day, seen, used_ids, fmt=None, kind=None, seed=None, ai=None):
    """Return (format, kind, challenges). Falls back to another kind when a bank runs out."""
    fmt = fmt or choose_format(settings, day)
    count = settings[fmt]["questions"]
    bank = challenge_manager.load_bank()
    rng = random.Random(seed if seed is not None else f"{day}:{len(seen)}")
    if count > 1 and not kind:  # a long video stays inside one template: today's first, others as backup
        order = list(dict.fromkeys(TEMPLATE_OF[k] for k in kind_order(settings, day)))
        for name in order:
            try:
                return generate(settings, day, seen, used_ids, fmt, name, seed, ai)
            except RuntimeError:
                continue
        raise RuntimeError("لا توجد أسئلة جديدة كافية في أي قالب")
    wants = kind or kind_order(settings, day)[0]
    if count == 1 and wants in ("challenges", "arena"):  # four full levels never fit a Short
        fmt, kind = "long", kind or "challenges"
        count = settings[fmt]["questions"]
    if count > 1:
        name = kind if kind in TEMPLATES else TEMPLATE_OF.get(kind)
        count = settings[fmt].get("segments", {}).get(name, count)
    slots = plan(settings, day, kind, count)
    picked, prints, ids = [], set(seen), set(used_ids)
    mixed = count > 1 and (not kind or kind in TEMPLATES)
    used_kinds, questions, answers = set(), set(), set()
    for index, candidates in enumerate(slots):
        level = level_for(day, index, count)
        challenge = None
        for candidate in candidates:
            if candidate not in REPEATABLE and any(c["type"] == candidate for c in picked):
                continue
            for attempt in range(60):
                made = ai(candidate, level) if ai and attempt < 3 else None
                if made:
                    made.update(type=candidate, template=TEMPLATE_OF[candidate])
                else:
                    try:
                        made = challenge_manager.build(candidate, rng, bank, ids, level)
                    except challenge_manager.BankExhausted:
                        break
                mark = fingerprint(made)
                if (mark in prints or made["question"] in {c["question"] for c in picked}
                        or made["data"].get("arena") in {c["data"].get("arena") for c in picked} - {None}
                        or content_validator.validate(made, bank)):
                    if "bank_id" in made["data"]:
                        ids.add(made["data"]["bank_id"])
                    continue
                text_kind = candidate in ("riddle", "quiz")
                if mixed and (made["question"] in questions or (text_kind and made["answer"] in answers)):
                    if "bank_id" in made["data"]:
                        ids.add(made["data"]["bank_id"])
                    continue
                made["fingerprint"] = mark
                challenge = made
                break
            if challenge:
                break
        if not challenge:
            raise RuntimeError("لا توجد أسئلة جديدة كافية: أضف أسئلة إلى data/challenges.json")
        prints.add(challenge["fingerprint"])
        ids.add(challenge["data"].get("bank_id"))
        picked.append(challenge)
        used_kinds.add(challenge["type"])
        questions.add(challenge["question"])
        if challenge["type"] in ("riddle", "quiz"):
            answers.add(challenge["answer"])
    return fmt, picked[0]["type"], picked
