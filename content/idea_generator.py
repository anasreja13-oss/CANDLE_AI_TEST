"""Chooses the format and type of the day and collects unused, verified challenges."""
import random
from datetime import date

from . import challenge_manager, content_validator
from .duplicate_detector import fingerprint
from .templates import TEMPLATE_OF, TEMPLATES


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
    """The candidate kinds of every slot. Long videos never repeat a kind back to back."""
    if kind and kind not in TEMPLATES:
        return [[kind]] * count
    if count == 1:
        return [list(TEMPLATES[kind]["kinds"]) if kind else kind_order(settings, day)]
    names = [kind] if kind else settings["challenge_types"]
    pools = [list(TEMPLATES[n]["kinds"]) for n in names]
    mixed = [p[i] for i in range(max(map(len, pools))) for p in pools if i < len(p)]
    start = date.fromisoformat(day).toordinal() % len(mixed)
    mixed = mixed[start:] + mixed[:start]
    return [mixed[i % len(mixed):] + mixed[:i % len(mixed)] for i in range(count)]


def generate(settings, day, seen, used_ids, fmt=None, kind=None, seed=None, ai=None):
    """Return (format, kind, challenges). Falls back to another kind when a bank runs out."""
    fmt = fmt or choose_format(settings, day)
    count = settings[fmt]["questions"]
    bank = challenge_manager.load_bank()
    rng = random.Random(seed if seed is not None else f"{day}:{len(seen)}")
    slots = plan(settings, day, kind, count)
    picked, prints, ids = [], set(seen), set(used_ids)
    for index, candidates in enumerate(slots):
        level = level_for(day, index, count)
        challenge = None
        for candidate in candidates:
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
                if mark in prints or content_validator.validate(made, bank):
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
    return fmt, picked[0]["type"], picked
