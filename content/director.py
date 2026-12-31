"""Gemini directs the video with one short code per small scene; Python turns the codes into picture and sound.

A code is  text|emoji|color|effect|sound   for example  "ركز جيداً|👀|red|zoom|transition".
Anything outside the lists below is replaced by a safe default, so a model can never break a render.
"""
import json
import random

EMOJI = "👀🏆👍🔔👆🤨🥳💪🤯👑👁👻😂🔥🤔😎😱🧠⚡⭐🎯🚀💡🔍🕵⏰✅❌🎉👏😅🙈📚🌍🔬🎨🐝🌙🔑💎🚨📌🤫😏🥇🎬❓"
COLORS = ("dark", "red", "pink", "green", "orange", "purple", "blue", "yellow")
EFFECTS = ("pop", "zoom", "slide", "drop", "shake")
SOUNDS = ("transition", "correct", "wrong", "intro", "outro", "tick")

LOCAL = {
    "intro": ["ركز جيداً|👀|red|zoom|intro", "هل تقبل التحدي؟|🔥|orange|shake|transition"],
    "before": ["استعد|⚡|blue|drop|transition", "فكر بهدوء|🧠|purple|slide|transition", "هذا أصعب|🤨|red|shake|transition",
               "ركز معي|🎯|green|zoom|transition", "لا تتسرع|⏰|orange|pop|tick", "انتبه للتفاصيل|🔍|blue|slide|transition"],
    "after": ["أحسنت|👏|green|pop|correct", "هل عرفتها؟|🤔|purple|slide|transition", "واصل|🚀|blue|drop|transition",
              "رائع|🎉|pink|zoom|correct", "مستواك يرتفع|⭐|orange|pop|transition", "لا تستسلم|💪|red|shake|transition"],
    "outro": ["كم كانت نتيجتك؟|🏆|purple|zoom|outro", "اشترك في قناة شمعة|🔔|red|pop|transition"],
}


def parse(code):
    """Return a card dict, or None when the code has no usable text."""
    if not isinstance(code, str):
        return None
    parts = [p.strip() for p in code.split("|")] + [""] * 4
    text, face, color, effect, sound = parts[:5]
    if not 0 < len(text) <= 40:
        return None
    return {"text": text, "face": face[:1] if face[:1] in EMOJI else None, "color": color if color in COLORS else "dark",
            "fx": effect if effect in EFFECTS else "pop", "sfx": sound if sound in SOUNDS else "transition"}


def local_direction(count, seed):
    rng = random.Random(seed)
    before = rng.sample(LOCAL["before"], len(LOCAL["before"]))
    after = rng.sample(LOCAL["after"], len(LOCAL["after"]))
    return {"intro": LOCAL["intro"], "outro": LOCAL["outro"],
            "segments": [[before[i % len(before)], after[i % len(after)]] for i in range(count)]}


def direct(challenges, gemini=None):
    """A complete, validated direction: Gemini's codes where valid, local ones elsewhere."""
    result = local_direction(len(challenges), challenges[0]["fingerprint"])
    wanted = gemini.direction([c["question"] for c in challenges], EMOJI, COLORS, EFFECTS, SOUNDS) if gemini else None
    if isinstance(wanted, dict):
        for key in ("intro", "outro"):
            codes = [c for c in wanted.get(key) or [] if parse(c)] if isinstance(wanted.get(key), list) else []
            result[key] = codes[:4] or result[key]
        given = wanted.get("segments") if isinstance(wanted.get("segments"), list) else []
        for i, pair in enumerate(given[:len(challenges)]):
            if isinstance(pair, list) and len(pair) == 2:
                result["segments"][i] = [new if parse(new) else old for new, old in zip(pair, result["segments"][i])]
    return result


def card_scene(code, challenge, number, total):
    card = parse(code)
    return {"kind": "card", "anim": True, "narration": card["text"], "challenge": challenge, "number": number,
            "total": total, **card}


def weave(scenes, challenges, direction):
    """Put the director's cards around every segment. The arena already has its own cards."""
    if all("arena" in c["data"] for c in challenges):
        return scenes
    total = len(challenges)
    body = [s for s in scenes if s["kind"] != "outro"]
    out = [card_scene(c, challenges[0], 1, total) for c in direction["intro"]]
    for number, challenge in enumerate(challenges, 1):
        before, after = direction["segments"][number - 1]
        out.append(card_scene(before, challenge, number, total))
        out += [s for s in body if s["number"] == number]
        out.append(card_scene(after, challenge, number, total))
    return out + [card_scene(c, challenges[-1], total, total) for c in direction["outro"]]
