"""Draws the challenge arena. Emoji use the Noto colour font when the system has it."""
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

from visual.templates import font, text_block

EMOJI = Path(__file__).resolve().parent.parent / "assets" / "emoji"  # PNGs exported from Noto Color Emoji
INK = {"dark": (25, 25, 30), "red": (222, 20, 40), "pink": (230, 0, 140), "green": (40, 190, 40),
       "orange": (245, 130, 10), "purple": (150, 0, 200), "blue": (20, 90, 220), "yellow": (240, 200, 0)}
NAMED = {"أحمر": (222, 20, 40), "أزرق": (20, 90, 220), "أخضر": (30, 160, 50), "أصفر": (225, 180, 0)}
STAGE_GREEN, WHITE, BLACK = (0, 152, 76), (253, 253, 253), (0, 0, 0)


@lru_cache(maxsize=64)
def emoji(char, size):
    path = EMOJI / f"{ord(char):x}.png"
    return Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS) if path.exists() else None


def paste(img, char, cx, cy, size):
    tile = emoji(char, max(8, size))
    if tile:
        img.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)


def _text(d, text, cx, y, width, size, color):
    """Big letters with a thick contrasting outline, as in the reference; shrinks to fit the width."""
    big = int(size * 1.35)
    stroke = (255, 255, 255) if d.im and getattr(d, "on_green", False) else (20, 20, 20)
    lines = []
    for part in text.split("\n"):
        line = ""
        for word in part.split():
            trial = f"{line} {word}".strip()
            if line and d.textlength(trial, font=font(big, "ExtraBold"), direction="rtl") > width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    fill_outline = stroke if color != INK["dark"] else (255, 255, 255)
    if color == INK["dark"]:
        color, fill_outline = (255, 255, 255), (20, 20, 20)
    for line in lines:
        d.text((cx, y), line, font=font(big, "ExtraBold"), fill=color, anchor="ma", direction="rtl",
               stroke_width=max(3, big // 10), stroke_fill=fill_outline)
        y += int(big * 1.45)
    return y


def _pop(t):
    return 1.0 if t > .22 else .6 + .55 * math.sin(t / .22 * math.pi / 2) - .15 * (t / .22) ** 4


def draw(scene, t, width, height):
    data, kind = scene["challenge"]["data"], scene["kind"]
    if kind == "card" and "fx" in scene:
        return _effect_card(scene, t, width, height)
    unit = min(width, height) // 8
    cx, cy = width // 2, height // 2
    if kind in ("stage", "answer"):
        return _stage(scene, t, width, height, unit)
    img = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    size = max(12, int(unit * _pop(t)))
    if kind == "card":
        lines = scene["text"].count("\n")
        _text(d, scene["text"], cx, cy - size - lines * size // 2, int(width * .92), size, INK[scene["color"]])
        if scene["face"]:
            paste(img, scene["face"], cx, cy + unit * (1.3 + lines * .5), int(size * 1.6))
    elif kind == "countdown":
        n = max(1, 3 - int(t))
        color = {3: INK["blue"], 2: INK["orange"], 1: INK["green"]}[n]
        d.text((cx, cy), str(n), font=font(max(12, int(unit * 2.6 * _pop(t % 1))), "ExtraBold"), fill=color, anchor="mm")
    elif kind == "subscribe":
        w, h = min(width * .8, unit * 8), unit * 1.5
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], int(h * .15), fill=(236, 236, 236))
        done = t > 1.1
        d.rounded_rectangle([cx - w * .12, cy - h * .25, cx + w * .26, cy + h * .25], int(h * .1),
                            fill=(90, 90, 90) if done else (225, 30, 40))
        d.text((cx + w * .07, cy), "مشترك" if done else "اشترك", font=font(int(h * .28)), fill=WHITE,
               anchor="mm", direction="rtl")
        paste(img, "👍", cx - w * .34, cy, int(h * .5))
        paste(img, "🔔", cx + w * .39, cy, int(h * .5))
        move = min(1.0, t / 1.0)
        paste(img, "👆", cx + w * .07 + (1 - move) * w * .3, cy + h * .3 + (1 - move) * h, int(h * .55))
    else:  # outro_card
        _text(d, "إذا خسرت اكتب تفاحة حمراء", cx, int(height * .27), int(width * .94), int(unit * .75), INK["red"])
        _text(d, "إذا فزت اكتب تفاحة خضراء", cx, int(height * .50), int(width * .94), int(unit * .75), INK["green"])
        paste(img, "⏬", cx, height * .76 + math.sin(t * 6) * unit * .15, unit)
    return img


def _effect_card(scene, t, width, height):
    """A director's card: one phrase and one emoji entering with the requested effect."""
    img = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    unit, cx, cy, fx = min(width, height) // 8, width // 2, height // 2, scene["fx"]
    p = min(1.0, t / .35)
    ease = 1 - (1 - p) ** 3
    size = unit
    if fx == "pop":
        size = max(12, int(unit * _pop(t)))
    elif fx == "zoom":
        size = max(12, int(unit * (.3 + .7 * ease + .03 * t)))
    x = cx + (int((1 - ease) * width) if fx == "slide" else 0)
    y = cy - size - (int((1 - ease) * height * .7) if fx == "drop" else 0)
    if fx == "shake" and t < .6:
        x += int(math.sin(t * 55) * unit * .35 * (1 - t / .6))
    _text(d, scene["text"], x, y, int(width * .9), size, INK[scene["color"]])
    if scene["face"]:
        bounce = abs(math.sin(t * 4)) * unit * .18
        paste(img, scene["face"], x, cy + unit * 1.7 - bounce, int(size * 1.7))
    return img


def _stage(scene, t, width, height, unit):
    data, i = scene["challenge"]["data"], scene["round"]
    mode, item = data["arena"], data["rounds"][i]
    level = item["level"]
    cx, cy = width // 2, height // 2
    name, color = [("المستوى السهل", "green"), ("المستوى المتوسط", "orange"), ("المستوى الصعب", "red"),
                   ("المستوى المستحيل", "purple")][level]
    background = STAGE_GREEN if mode == "hold" else WHITE
    img = Image.new("RGB", (width, height), background)
    d = ImageDraw.Draw(img)
    d.on_green = mode == "hold"
    _text(d, name, cx, int(height * .10), int(width * .7), int(unit * .7), INK[color])
    _text(d, data["rule"], cx, int(height * .82), int(width * .7), int(unit * .75), INK["red"])
    progress = min(1.0, t / max(.1, scene.get("duration", 1))) if scene["kind"] == "stage" else 1.0
    if mode == "hold":
        for x in (unit * 1.1, width - unit * 1.1):
            for y in (unit * 1.1, height - unit * 1.1):
                paste(img, "👁", x, y, int(unit * 1.1))
                r = unit * .75
                d.ellipse([x - r, y - r, x + r, y + r], outline=INK["red"], width=max(4, unit // 10))
                d.line([(x - r * .7, y - r * .7), (x + r * .7, y + r * .7)], fill=INK["red"], width=max(4, unit // 10))
        w, h = int(width * .6), unit // 2
        left = cx - w // 2
        d.rounded_rectangle([left, cy - h // 2, left + w, cy + h // 2], h // 2, fill=(215, 215, 215), outline=WHITE, width=4)
        bar = Image.new("RGB", (w, h), (20, 20, 20))
        bd = ImageDraw.Draw(bar)
        for x in range(-h, w + h, h):
            x += int(t * h) % h
            bd.polygon([(x, h), (x + h // 2, h), (x + h + h // 2, 0), (x + h, 0)], fill=INK["orange"])
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, max(h, int(w * progress)), h], h // 2, fill=255)
        img.paste(bar, (left, cy - h // 2), mask)
        paste(img, "👻", left + w * progress, cy, unit)
        rng = random.Random(f"{data['uid']}-distract")
        for n in range([0, 2, 6, 12][level]):  # moving distractions, more on every level; nothing flashes
            vx, vy = rng.uniform(.05, .16) * (1 + level * .4), rng.uniform(.04, .12) * (1 + level * .4)
            x = abs((rng.random() + vx * t) % 2 - 1) * width
            y = height * .2 + abs((rng.random() + vy * t) % 2 - 1) * height * .6
            paste(img, "👻😂👀🤯"[n % 4], x, y, int(unit * (.7 + .25 * level)))
    elif mode == "jokes":
        _text(d, item["text"], cx, int(height * .30), int(width * .84), int(unit * .6), INK["dark"])
        for n in range(level * 3):
            x = abs((n * .37 + t * (.1 + .03 * n)) % 2 - 1) * width
            paste(img, "😂👻🤯"[n % 3], x, height * (.62 + .1 * (n % 2)), int(unit * .8))
        paste(img, "😂", cx, height * .72, int(unit * (1 + .15 * math.sin(t * 7))))
    elif mode == "cups":
        _cups(img, d, item, t, scene, width, height, unit)
    elif mode == "count":
        rng = random.Random(f"{data['uid']}-{i}")
        total, decoys = item["answer"], item["decoys"]
        balls = [True] * total + [False] * decoys
        rng.shuffle(balls)
        counted, window = 0, [1.3, 1.1, .9, .7][level]
        for n, real in enumerate(balls):
            start = n * (scene.get("duration", 1) - window - .1) / len(balls) if scene["kind"] == "stage" else 0
            x, y = rng.uniform(.12, .88) * width, rng.uniform(.3, .6) * height
            answering = scene["kind"] == "answer"
            if (answering and real) or (not answering and start <= t < start + window):
                r = unit * [.42, .38, .33, .28][level]
                d.ellipse([x - r, y - r, x + r, y + r], fill=INK["blue"] if real else INK["red"])
                if answering:
                    counted += 1
                    d.text((x, y), str(counted), font=font(max(10, int(r))), fill=WHITE, anchor="mm")
        if decoys:
            _text(d, "الزرقاء فقط", cx, int(height * .22), int(width * .8), int(unit * .45), INK["blue"])
    else:
        step = max(.1, scene.get("duration", 1)) / len(item["words"])
        k = min(len(item["words"]) - 1, int(t / step))
        size = max(12, int(unit * 1.8 * _pop(t % step)))
        ink = NAMED.get(item["inks"][k], INK["dark"])
        _text(d, item["words"][k], cx, cy - size // 2, int(width * .8), size, ink)
    if scene["kind"] == "answer":
        _text(d, scene["text"], cx, int(height * .66), int(width * .8), int(unit * .6), INK["green"])
    return img


def _cups(img, d, item, t, scene, width, height, unit):
    count = item["cups"]
    y = height * .55
    slots = [width * (.86 - .72 * n / (count - 1)) for n in range(count)]  # numbered right to left
    unit = int(min(unit, width / (count * 2.7)))
    lift_time = 1.2
    span = max(.1, scene.get("duration", 1) - lift_time - .8) / len(item["swaps"])
    order = list(range(count))  # order[slot] = cup
    x = list(slots)
    done = len(item["swaps"]) if scene["kind"] == "answer" else max(0, min(len(item["swaps"]), int((t - lift_time) / span)))
    for a, b in item["swaps"][:done]:
        order[a], order[b] = order[b], order[a]
    for slot, cup in enumerate(order):
        x[cup] = slots[slot]
    if scene["kind"] == "stage" and t > lift_time and done < len(item["swaps"]):
        a, b = item["swaps"][done]
        f = (t - lift_time) / span - done
        x[order[a]] += (slots[b] - slots[a]) * f
        x[order[b]] += (slots[a] - slots[b]) * f
    ball_cup, lifted = item["start"], scene["kind"] == "answer" or t < lift_time
    for cup in range(count):
        up = unit * 1.6 if lifted and cup == ball_cup else 0
        if up:
            d.ellipse([x[cup] - unit * .4, y + unit * .3, x[cup] + unit * .4, y + unit * 1.1], fill=INK["blue"])
        d.polygon([(x[cup] - unit * .65, y - unit - up), (x[cup] + unit * .65, y - unit - up),
                   (x[cup] + unit, y + unit - up), (x[cup] - unit, y + unit - up)], fill=INK["red"], outline=BLACK)
    for n, slot in enumerate(slots, 1):
        d.text((slot, y + unit * 1.5), str(n), font=font(int(unit * .6), "ExtraBold"), fill=BLACK, anchor="mm")
