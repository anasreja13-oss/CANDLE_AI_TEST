"""Draws the picture of a generated challenge inside a box (x0, y0, x1, y1)."""
import math

from content.visual_challenges import COLORS

from .templates import DARK, GREEN, WHITE, font


def _shape(draw, shape, color, cx, cy, r):
    fill = COLORS[color]
    if shape == "circle":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    elif shape == "square":
        draw.rectangle([cx - r * .85, cy - r * .85, cx + r * .85, cy + r * .85], fill=fill)
    elif shape == "heart":
        draw.ellipse([cx - r, cy - r * .8, cx, cy + r * .2], fill=fill)
        draw.ellipse([cx, cy - r * .8, cx + r, cy + r * .2], fill=fill)
        draw.polygon([(cx - r * .95, cy - r * .1), (cx + r * .95, cy - r * .1), (cx, cy + r)], fill=fill)
    else:
        n = {"triangle": 3, "diamond": 4, "star": 10}[shape]
        points = []
        for i in range(n):
            rr = r * (.45 if shape == "star" and i % 2 else 1.05)
            a = -math.pi / 2 + i * 2 * math.pi / n
            points.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        draw.polygon(points, fill=fill)


def _grid(box, rows, cols):
    """Cell centres numbered right to left, top to bottom, and the radius that fits."""
    x0, y0, x1, y1 = box
    size = min((x1 - x0) / cols, (y1 - y0) / rows)
    left, top = (x0 + x1 - size * cols) / 2, (y0 + y1 - size * rows) / 2
    cells = [(left + size * (cols - c - .5), top + size * (r + .5)) for r in range(rows) for c in range(cols)]
    return cells, size


def _number(draw, n, cx, cy, size):
    draw.text((cx + size * .36, cy - size * .34), str(n), font=font(max(14, int(size * .2))), fill=WHITE,
              anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))


def _mark(draw, cx, cy, size):
    draw.ellipse([cx - size * .5, cy - size * .5, cx + size * .5, cy + size * .5],
                 outline=GREEN, width=max(4, int(size * .08)))


def _face(draw, cx, cy, r, feature):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 205, 60))
    line = max(2, int(r * .12))
    for side in (-1, 1):
        ex = cx + side * r * .36
        if feature == "eyes" and side == 1:
            draw.line([(ex - r * .16, cy - r * .22), (ex + r * .16, cy - r * .22)], fill=DARK, width=line)
        else:
            draw.ellipse([ex - r * .12, cy - r * .34, ex + r * .12, cy - r * .1], fill=DARK)
        if feature == "brows":
            draw.line([(ex - r * .2, cy - r * .55), (ex + r * .2, cy - r * .5)], fill=DARK, width=line)
    mouth = [cx - r * .5, cy - r * .1, cx + r * .5, cy + r * .6]
    if feature == "mouth":
        draw.arc([mouth[0], mouth[1] + r * .4, mouth[2], mouth[3] + r * .4], 200, 340, fill=DARK, width=line)
    else:
        draw.arc(mouth, 20, 160, fill=DARK, width=line)


def _row(draw, items, box, marked=None):
    cols = 4 if len(items) > 4 else len(items)
    cells, size = _grid(box, math.ceil(len(items) / cols), cols)
    for i, (item, (cx, cy)) in enumerate(zip(items, cells)):
        _shape(draw, *item, cx, cy, size * .34)
        _number(draw, i + 1, cx, cy, size)
        if i == marked:
            _mark(draw, cx, cy, size)


def draw_figure(draw, challenge, box, stage):
    """stage: memorize, question or reveal."""
    kind, data = challenge["type"], challenge["data"]
    x0, y0, x1, y1 = box
    reveal = stage == "reveal"
    draw.rounded_rectangle(box, 30, fill=(0, 0, 0, 120))
    if kind == "faces":
        cells, size = _grid(box, data["rows"], data["cols"])
        for n, (cx, cy) in enumerate(cells, 1):
            _face(draw, cx, cy, size * .34, data["feature"] if n == data["odd"] else None)
            _number(draw, n, cx, cy, size)
            if reveal and n == data["odd"]:
                _mark(draw, cx, cy, size)
    elif kind == "diff":
        count = len(data["left"])
        cols = 2 if count == 4 else 3 if count < 12 else 4
        rows = count // cols + (count % cols > 0)
        tall = (y1 - y0) > (x1 - x0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        panels = [(x0, y0, x1, my - 6), (x0, my + 6, x1, y1)] if tall else [(mx + 6, y0, x1, y1), (x0, y0, mx - 6, y1)]
        for items, panel in zip((data["left"], data["right"]), panels):
            draw.rounded_rectangle(panel, 24, outline=WHITE, width=3)
            cells, size = _grid(panel, rows, cols)
            for n, (item, (cx, cy)) in enumerate(zip(items, cells), 1):
                _shape(draw, *item, cx, cy, size * .3)
                _number(draw, n, cx, cy, size)
                if reveal and n == data["cell"]:
                    _mark(draw, cx, cy, size)
    elif kind == "stroop":
        step = (y1 - y0) / len(data["words"])
        for i, (word, ink) in enumerate(zip(data["words"], data["inks"])):
            y = y0 + step * (i + .5)
            draw.text(((x0 + x1) / 2, y), f"{i + 1}.  {word}", font=font(int(min(step * .62, (x1 - x0) * .13)), "ExtraBold"),
                      fill=COLORS[ink], anchor="mm", direction="rtl", stroke_width=3, stroke_fill=WHITE)
    elif kind == "math":
        size = int((x1 - x0) * .09)
        draw.text(((x0 + x1) / 2, (y0 + y1) / 2), data["expression"], font=font(size, "ExtraBold"), fill=WHITE,
                  anchor="mm", direction="ltr")
    elif stage == "memorize":
        _row(draw, data["memorize"], box)
    elif reveal:
        _row(draw, data["memorize"], box, data.get("position", None) if kind == "sequence"
             else next(i for i, item in enumerate(data["memorize"]) if item not in data["after"]))
    elif kind == "vanish":
        _row(draw, data["after"], box)
    else:
        draw.text(((x0 + x1) / 2, (y0 + y1) / 2), "؟", font=font(int((y1 - y0) * .5), "ExtraBold"), fill=WHITE, anchor="mm")


def has_figure(challenge):
    return challenge["type"] in ("faces", "diff", "stroop", "math", "sequence", "vanish")
