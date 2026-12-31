"""The production line shared by both editions. It never publishes anything."""
import json
import os
import shutil
from pathlib import Path

from audio import audio_manager, synth
from audio.tts_engine import Narrator
from content import director, idea_generator, script_generator
from content.gemini_provider import Gemini
from core import quality
from database.database import dump_json
from intro_generator import challenge_intro_generator
from video import assemble, export, renderer, subtitles
from visual import scene_builder

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def check_tools():
    missing = [t for t in ("ffmpeg", "ffprobe") if not shutil.which(t)]
    if missing:
        raise RuntimeError("أدوات ناقصة: " + ", ".join(missing))


def produce(settings, db, run_id, day, out_dir, log, fmt=None, kind=None, seed=None):
    """Create video, thumbnail, script and metadata. Returns a result dict."""
    check_tools()
    synth.ensure_all(ASSETS)
    out = Path(out_dir) / run_id
    out.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(out).free < 1_500_000_000:
        raise RuntimeError("مساحة التخزين غير كافية")
    seen, used_ids = db.seen()
    key, ai, gemini = os.environ.get("GEMINI_API_KEY", "").strip(), None, None
    if key and settings["gemini"]["enabled"]:
        previous = [r[0] for r in db.conn.execute("SELECT question FROM challenges ORDER BY created_at")]
        gemini = Gemini(key, settings["gemini"]["models"], log, previous)
        ai = gemini.challenge
    else:
        log.warning("GEMINI_API_KEY غير موجود: الأسئلة من البنك المحلي")
    fmt, kind, challenges = idea_generator.generate(settings, day, seen, used_ids, fmt, kind, seed, ai)
    log.info("الفكرة: %s / %s (%d سؤال)", kind, fmt, len(challenges))
    if kind == "arena":
        fmt = "long"  # four full levels do not fit a Short
    block = settings[fmt]
    scenes = script_generator.build_scenes(kind, challenges, fmt, block["think_seconds"],
                                           settings["options_from_level"])
    scenes = director.weave(scenes, challenges, director.direct(challenges, gemini))
    meta = script_generator.build_metadata(kind, challenges, fmt, day)
    narrator = Narrator(settings["voice"], log)
    narrator.vowel = gemini.vowel if gemini else None
    intro = None
    if settings["intro"]["enabled"] and kind != "arena":  # the arena opens with its own text cards
        request = {**script_generator.intro_request(kind, challenges), "kind": kind, "format": fmt,
                   "width": block["width"], "height": block["height"], "fps": settings["export"]["fps"],
                   "duration_seconds": settings["intro"]["duration_seconds"], "style": settings["intro"]["style"]}
        intro = challenge_intro_generator.generate(request, out / "intro", log, settings["voice"],
                                                   settings["audio"], settings["export"], narrator)
    voices, engine = narrator.narrate([s["narration"] for s in scenes], out / "audio")
    clock = 0.0
    for scene, voice in zip(scenes, voices):
        if scene["kind"] in ("countdown", "memorize", "illusion", "stage"):
            duration = float(scene["seconds"])
            if voice:  # never cut the narration off
                duration = max(duration, len(audio_manager.decode(voice)) / audio_manager.RATE + 0.5)
        else:
            spoken = len(audio_manager.decode(voice)) / audio_manager.RATE
            tail = {"reveal": 1.4, "outro": 1.6}.get(scene["kind"], 0.6)
            duration = spoken + 0.3 + tail
        duration = round(duration * settings["export"]["fps"]) / settings["export"]["fps"]
        scene.update(start=clock, duration=duration, voice=voice)
        clock += duration
    offset = intro["duration"] if intro else 0.0
    total = clock + offset
    if intro and intro["voice_engine"] != "edge-tts":
        engine = intro["voice_engine"]
    if fmt == "long" and total < block.get("min_seconds", 0):
        raise RuntimeError(f"الفيديو الطويل {total:.0f}ث أقصر من الحد الأدنى {block['min_seconds']}ث")
    if total > block["max_seconds"]:
        raise RuntimeError(f"المدة {total:.0f}ث تتجاوز الحد؛ قلّل عدد الأسئلة")
    script_path = out / "script.json"
    script_path.write_text(json.dumps(
        {"metadata": meta, "scenes": [{k: v for k, v in s.items() if k != "voice"} for s in scenes]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    db.set_video(run_id, day, "rendering", format=fmt, type=kind, idea=meta["title"],
                 script=dump_json([s["narration"] for s in scenes]))
    mix_path, video_path = out / "mix.wav", out / "video.mp4"
    audio_manager.mix(scenes, kind, ASSETS, settings, mix_path)
    body_path = out / "body.mp4" if intro else video_path
    renderer.render(scenes, kind, block["width"], block["height"], mix_path, body_path, settings["export"])
    if intro:
        assemble.concat([intro["video"], body_path], video_path)
        body_path.unlink()
    report = export.verify(video_path, block["width"], block["height"], total, block["max_seconds"])
    captions = [(0.3, offset, intro["narration"])] if intro else []
    captions += [(offset + s["start"] + 0.3, offset + s["start"] + s["duration"], s["narration"])
                 for s in scenes if s["narration"]]
    subtitles.write_srt(captions, out / "captions.srt")
    thumb = out / "thumbnail.jpg"
    scene_builder.thumbnail(kind, script_generator.STYLE[kind]["name"], challenges[0], fmt, thumb)
    if not 10_000 < thumb.stat().st_size < 2_000_000:
        raise RuntimeError("الصورة المصغرة غير صالحة")
    mix_path.unlink()
    points, breakdown = quality.score(report, engine, intro and intro["duration"], thumb.stat().st_size)
    if points < settings["min_quality_score"]:
        raise RuntimeError(f"درجة الجودة {points} أقل من الحد {settings['min_quality_score']}: {breakdown}")
    report.update(quality=points, intro_seconds=intro and intro["duration"], intro_style=intro and intro["style"])
    db.add_challenges(run_id, challenges)
    db.set_video(run_id, day, "rendered", result=dump_json(report))
    log.info("اكتمل الإنتاج: %s", report)
    return {"run_id": run_id, "day": day, "format": fmt, "type": kind,
            "template": challenges[0]["template"], "title": meta["title"], "voice_engine": engine,
            "ai_questions": sum(c["data"].get("source") == "gemini" for c in challenges),
            "video": str(video_path), "thumbnail": str(thumb), "script": str(script_path),
            "metadata": meta, "checks": report}
