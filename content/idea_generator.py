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


def generate(settings, day, seen, used_ids, fmt=None, kind=None, seed=None):
    """Return (format, kind, challenges). Falls back to another kind when a bank runs out."""
    fmt = fmt or choose_format(settings, day)
    count = settings[fmt]["questions"]
    bank = challenge_manager.load_bank()
    rng = random.Random(seed if seed is not None else f"{day}:{len(seen)}")
    if kind in TEMPLATES:
        candidates = list(TEMPLATES[kind]["kinds"])
    else:
        candidates = [kind] if kind else kind_order(settings, day)
    for candidate in candidates:
        picked, prints, ids = [], set(seen), set(used_ids)
        for _ in range(count * 60):
            try:
                challenge = challenge_manager.build(candidate, rng, bank, ids, level_for(day, len(picked), count))
            except challenge_manager.BankExhausted:
                break
            mark = fingerprint(challenge)
            if mark in prints or content_validator.validate(challenge, bank):
                if "bank_id" in challenge["data"]:
                    ids.add(challenge["data"]["bank_id"])
                continue
            challenge["fingerprint"] = mark
            prints.add(mark)
            ids.add(challenge["data"].get("bank_id"))
            picked.append(challenge)
            if len(picked) == count:
                return fmt, candidate, picked
    raise RuntimeError("لا توجد أسئلة جديدة كافية: أضف أسئلة إلى data/challenges.json")
