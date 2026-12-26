"""Builds, renders and validates the intro segment.

Input  (dict): template, title, hook, rules, level (or None), seed, kind,
               format, width, height, fps, duration_seconds, style ("auto" or a name)
Output (dict): video (path), duration, style, narration, voice_engine
CLI:  python -m intro_generator.challenge_intro_generator request.json out_folder
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from audio import audio_manager, synth
from audio.tts_engine import Narrator
from video import export
from video.renderer import ease, encode
from visual.templates import THEMES, WHITE, background, candle, text_block

from .intro_templates import STYLES

ASSETS = Path(__file__).resolve().parent.parent / "assets"
REQUIRED = ("template", "kind", "title", "hook", "rules", "width", "height", "fps", "duration_seconds", "seed")


def choose_style(request):
    styles = STYLES[request["template"]]
    wanted = request.get("style", "auto")
    if wanted != "auto":
        if wanted not in styles:
            raise ValueError(f"unknown intro style: {wanted}")
        return wanted
    return random.Random(request["seed"]).choice(sorted(styles))


def _layer(request, part, y_fraction, size, color):
    img = Image.new("RGBA", (request["width"], request["height"]), (0, 0, 0, 0))
    text_block(ImageDraw.Draw(img), part, request["width"] // 2, int(request["height"] * y_fraction),
               int(request["width"] * .86), size, color, "ExtraBold", 3)
    return img


def _frames(request, style, seconds):
    width, height, fps = request["width"], request["height"], request["fps"]
    motion, energy = STYLES[request["template"]][style]
    theme = THEMES[request["kind"]]
    base = background(request["kind"], width, height).convert("RGB")
    unit, tall = min(width, height) // 9, height > width
    subtitle = request["rules"] + (f" | المستوى: {request['level']}" if request.get("level") else "")
    layers = [(0.0, _layer(request, request["title"], .40 if tall else .36, int(unit * 1.2), theme["accent"])),
              (seconds * .25, _layer(request, request["hook"], .53 if tall else .55, int(unit * .62), WHITE)),
              (seconds * .55, _layer(request, subtitle, .70 if tall else .76, int(unit * .46), WHITE))]
    rng = random.Random(request["seed"])
    dots = [(rng.randrange(width), rng.randrange(height), rng.uniform(30, 120), rng.randint(3, 9))
            for _ in range(int(20 + 40 * energy))]
    for n in range(round(seconds * fps)):
        now = n / fps
        frame = base.copy()
        draw = ImageDraw.Draw(frame, "RGBA")
        for x, y, speed, r in dots:
            py = (y - speed * now * (0.4 + energy)) % height
            draw.ellipse([x - r, py - r, x + r, py + r], fill=theme["accent"] + (90,))
        candle(draw, width // 2, int(height * (.24 if tall else .2)),
               unit * (2 if tall else 1.45) * (0.6 + 0.4 * ease(now / .8)), now)
        for start, layer in layers:
            progress = ease((now - start) / 0.6)
            if progress <= 0:
                continue
            dx = dy = 0
            piece = layer
            if motion == "rise":
                dy = int((1 - progress) * unit * 2)
            elif motion == "slide":
                dx = int((1 - progress) * width * .5)
            elif motion == "shake":
                dx = int(math.sin(now * 40) * unit * .25 * (1 - progress))
            elif motion == "zoom" and progress < .995:
                scale = 1.35 - .35 * progress
                big = layer.resize((int(width * scale), int(height * scale)), Image.BILINEAR)
                left, top = (big.width - width) // 2, (big.height - height) // 2
                piece = big.crop((left, top, left + width, top + height))
            mask = piece.getchannel("A")
            if progress < .995:
                mask = mask.point(lambda a, p=progress: int(a * p))
            frame.paste(piece, (dx, dy), mask)
        yield frame


def generate(request, out_dir, log, voice_settings, audio_settings, export_settings, narrator=None):
    missing = [k for k in REQUIRED if k not in request]
    if missing:
        raise ValueError(f"intro request is missing: {', '.join(missing)}")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    synth.ensure_all(ASSETS)
    style = choose_style(request)
    narration = f"{request['hook']} {request['rules']}."
    narrator = narrator or Narrator(voice_settings, log)
    voices, engine = narrator.narrate([narration], out / "intro_audio")
    spoken = len(audio_manager.decode(voices[0])) / audio_manager.RATE
    seconds = max(float(request["duration_seconds"]), spoken + 0.6)
    if seconds > 10:
        log.warning("intro narration is long (%.1fs); speaking the hook only", spoken)
        narration = request["hook"]
        voices, engine = narrator.narrate([narration], out / "intro_audio_short")
        spoken = len(audio_manager.decode(voices[0])) / audio_manager.RATE
        seconds = max(float(request["duration_seconds"]), spoken + 0.6)
        if seconds > 10:
            raise RuntimeError("intro would exceed 10 seconds")
    seconds = round(seconds * request["fps"]) / request["fps"]
    mix = out / "intro_mix.wav"
    audio_manager.mix([{"kind": "intro", "start": 0.0, "duration": seconds, "voice": voices[0]}],
                      request["kind"], ASSETS, {"audio": audio_settings}, mix)
    video = out / "intro.mp4"
    encode(_frames(request, style, seconds), request["width"], request["height"], mix, video,
           {**export_settings, "fps": request["fps"]})
    export.verify(video, request["width"], request["height"], seconds, 11)
    mix.unlink()
    return {"video": str(video), "duration": seconds, "style": style, "narration": narration, "voice_engine": engine}


if __name__ == "__main__":
    from core.logger import get_logger
    from core.settings import load_settings
    cfg = load_settings()
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(generate(data, sys.argv[2], get_logger(), cfg["voice"], cfg["audio"], cfg["export"]),
                     ensure_ascii=False, indent=2))
