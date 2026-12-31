"""Full-frame animation for detective scenes and optical illusions. Everything is drawn in code."""
import math

from PIL import Image, ImageDraw, ImageFilter

from video import arena_draw
from visual.templates import DARK, GREEN, WHITE, font, text_block

COATS = [(220, 80, 80), (80, 140, 220), (90, 180, 110)]
SKIN, GOLD = (241, 194, 155), (255, 200, 60)


def _room(width, height, t):
    img = Image.new("RGB", (width, height), (24, 30, 52))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, int(height * .72), width, height], fill=(62, 44, 36))
    wx, wy, s = int(width * .08), int(height * .08), min(width, height) // 4
    d.rectangle([wx, wy, wx + s, wy + s], fill=(12, 18, 40), outline=(150, 120, 90), width=8)
    d.ellipse([wx + s * .55, wy + s * .12, wx + s * .85, wy + s * .42], fill=(250, 240, 200))
    lx = width * .5 + math.sin(t * 1.6) * width * .02  # swinging lamp
    d.line([(width * .5, 0), (lx, height * .06)], fill=(150, 150, 160), width=4)
    d.polygon([(lx, height * .06), (width * .22, height * .72), (width * .78, height * .72)], fill=(255, 220, 140, 30))
    return img


def _person(d, x, ground, h, color, t, talking=False, caught=False, hat=False):
    bob = math.sin(t * 3) * h * .012
    top, r = ground - h + bob, h * .17
    d.ellipse([x - h * .28, ground - h * .03, x + h * .28, ground + h * .03], fill=(0, 0, 0, 90))
    d.rounded_rectangle([x - h * .2, top + r * 1.9, x + h * .2, ground - h * .12], int(h * .1), fill=color)
    for side in (-1, 1):
        wave = math.sin(t * 6 + side) * h * .05 if talking else 0
        d.line([(x + side * h * .18, top + r * 2.4), (x + side * h * .3, top + r * 3.6 - wave)], fill=color, width=int(h * .07))
        d.line([(x + side * h * .1, ground - h * .14), (x + side * h * .1, ground)], fill=DARK, width=int(h * .08))
    d.ellipse([x - r, top, x + r, top + 2 * r], fill=SKIN)
    blink = (t % 3.1) < .12
    for side in (-1, 1):
        ex, ey = x + side * r * .38, top + r * .85
        if blink:
            d.line([(ex - r * .12, ey), (ex + r * .12, ey)], fill=DARK, width=3)
        else:
            d.ellipse([ex - r * .1, ey - r * .12, ex + r * .1, ey + r * .12], fill=DARK)
    mouth = r * (.08 + .22 * abs(math.sin(t * 11))) if talking else r * .05
    d.ellipse([x - r * .28, top + r * 1.4 - mouth / 2, x + r * .28, top + r * 1.4 + mouth / 2], fill=(120, 40, 40))
    if hat:
        d.rectangle([x - r * 1.25, top + r * .2, x + r * 1.25, top + r * .42], fill=(90, 60, 40))
        d.rounded_rectangle([x - r * .75, top - r * .45, x + r * .75, top + r * .3], int(r * .3), fill=(110, 76, 52))
    if caught:
        for i in range(-3, 4):
            d.line([(x + i * h * .11, top - r * .3), (x + i * h * .11, ground)], fill=(200, 200, 210), width=max(4, int(h * .02)))


def _card(d, text, width, y, unit, color=WHITE):
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    bottom = text_block(probe, text, width // 2, y, int(width * .84), unit, color, "ExtraBold", 2)
    d.rounded_rectangle([int(width * .05), y - unit // 2, int(width * .95), bottom + unit // 3], unit // 2, fill=(0, 0, 0, 170))
    text_block(d, text, width // 2, y, int(width * .84), unit, color, "ExtraBold", 2)


def detective(scene, t, width, height):
    data, kind = scene["challenge"]["data"], scene["kind"]
    img = _room(width, height, t)
    d = ImageDraw.Draw(img, "RGBA")
    unit, ground, tall = min(width, height) // 17, int(height * .92), height > width
    h = int(min(height * .38, width * (.62 if tall else .3)))
    enter = min(1.0, t / 1.2)
    if kind == "case":
        _card(d, f"قضية {data['title']}", width, int(height * .08), int(unit * 1.3), GOLD)
        _card(d, data["setup"], width, int(height * .27), unit)
        x = int(-h + (width * .5 + h) * (1 - (1 - enter) ** 3))
        _person(d, x, ground, h, (130, 100, 70), t, talking=t > 1.2, hat=True)
    elif kind == "suspect":
        i = scene["suspect"]
        name, words = data["suspects"][i]
        _card(d, name, width, int(height * .09), unit, GOLD)
        _card(d, f"«{words}»", width, int(height * .28), int(unit * 1.15))
        x = int(width + h - (width * .5 + h) * (1 - (1 - enter) ** 3))
        _person(d, x, ground, int(h * 1.15), COATS[i], t, talking=t > .9)
    else:
        reveal, culprit = kind == "reveal", data["culprit"]
        heading = f"الكاذب: {scene['challenge']['answer']}" if reveal else "من الكاذب؟"
        _card(d, heading, width, int(height * .07), int(unit * 1.2), GREEN if reveal else GOLD)
        _card(d, scene["challenge"]["explanation"] if reveal else data["setup"], width, int(height * .24), int(unit * .85))
        small = int(min(height * .3, width * .27))
        for i, (name, _) in enumerate(data["suspects"]):
            x = int(width * (.82 - .32 * i))  # right to left
            if reveal and i == culprit:
                d.polygon([(x, height * .4), (x - small * .5, ground), (x + small * .5, ground)], fill=(255, 240, 160, 90))
            _person(d, x, ground - unit, small, COATS[i], t + i, caught=reveal and i == culprit and t > .6)
            d.text((x, ground - unit * .2), name.split("،")[0].split(" و")[0], font=font(int(unit * .75)), fill=WHITE,
                   anchor="mm", direction="rtl")
        if kind == "countdown":
            left = max(0.0, scene["duration"] - t)
            cx, cy, r = int(width * .5), int(height * .49), int(unit * 1.3)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, 190))
            d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * left / scene["duration"], fill=GOLD, width=r // 6)
            d.text((cx, cy), str(math.ceil(left) or 1), font=font(r, "ExtraBold"), fill=WHITE, anchor="mm")
    return img


def illusion(scene, t, width, height):
    data, reveal = scene["challenge"]["data"], scene["kind"] == "reveal"
    kind = data["illusion"]
    cx, cy, size = width // 2, int(height * .57), int(min(width, height * .7) * .4)
    bg = {"troxler": (190, 190, 190), "blindness": (10, 10, 14), "afterimage": (225, 225, 225)}[kind]
    img = Image.new("RGB", (width, height), bg)
    d = ImageDraw.Draw(img)
    turn = data["variant"] % 360
    if kind == "troxler":
        soft = Image.new("RGB", (width, height), bg)
        sd = ImageDraw.Draw(soft)
        for i, color in enumerate([(235, 160, 190), (160, 190, 235), (170, 225, 185), (235, 215, 150)] * 2):
            a = math.radians(turn + i * 45)
            x, y, r = cx + size * math.cos(a), cy + size * math.sin(a), size * .17
            sd.ellipse([x - r, y - r, x + r, y + r], fill=color)
        img = soft.filter(ImageFilter.GaussianBlur(size * .09))
        d = ImageDraw.Draw(img)
    elif kind == "blindness":
        spin, step, arm = t * .9, size * .34, size * .05
        for gx in range(-4, 5):
            for gy in range(-4, 5):
                x, y = gx * step * math.cos(spin) - gy * step * math.sin(spin), gx * step * math.sin(spin) + gy * step * math.cos(spin)
                if math.hypot(x, y) > size * 1.2:
                    continue
                d.line([(cx + x - arm, cy + y), (cx + x + arm, cy + y)], fill=(40, 70, 230), width=5)
                d.line([(cx + x, cy + y - arm), (cx + x, cy + y + arm)], fill=(40, 70, 230), width=5)
        for i in range(3):
            a = math.radians(-90 + i * 120)
            x, y, r = cx + size * .75 * math.cos(a), cy + size * .75 * math.sin(a), size * .055
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 225, 0))
    elif not reveal:  # afterimage: cyan heart, seen later as reddish
        r, color = size * .9, (0, 215, 215)
        d.ellipse([cx - r, cy - r * .8, cx, cy + r * .2], fill=color)
        d.ellipse([cx, cy - r * .8, cx + r, cy + r * .2], fill=color)
        d.polygon([(cx - r * .95, cy - r * .1), (cx + r * .95, cy - r * .1), (cx, cy + r)], fill=color)
    dot = 9 + (2 * math.sin(t * 5) if kind != "afterimage" else 0)
    d.ellipse([cx - dot, cy - dot, cx + dot, cy + dot], fill=(20, 20, 20) if kind != "blindness" else (60, 255, 90))
    d = ImageDraw.Draw(img, "RGBA")
    unit = min(width, height) // 18
    text = f"{scene['challenge']['answer']}: {scene['challenge']['explanation']}" if reveal else scene["challenge"]["question"]
    _card(d, text, width, int(height * .06), unit, GOLD)
    if not reveal:
        left = math.ceil(max(0.0, scene["duration"] - t))
        d.text((width - unit * 2, height - unit * 2), str(left), font=font(int(unit * 1.4), "ExtraBold"), fill=DARK
               if kind != "blindness" else WHITE, anchor="mm", stroke_width=2, stroke_fill=GOLD)
    return img


def draw(scene, t, width, height):
    if scene["kind"] == "card" or "arena" in scene["challenge"]["data"]:
        return arena_draw.draw(scene, t, width, height)
    render = detective if "suspects" in scene["challenge"]["data"] else illusion
    return render(scene, t, width, height)
