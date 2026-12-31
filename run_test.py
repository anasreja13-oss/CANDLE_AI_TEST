"""TEST runner: makes real sample videos. It imports no publishing or state code."""
import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

from content.templates import TEMPLATES
from core import pipeline
from core.logger import get_logger
from core.settings import load_settings
from database.database import Database

ROOT = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", choices=["all", *TEMPLATES], default="all")
    parser.add_argument("--format", choices=["short", "long"], default="short")
    parser.add_argument("--out", default=str(ROOT / "output"))
    args = parser.parse_args(argv)
    settings, log, out = load_settings(), get_logger(), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    db = Database(out / "test.sqlite3")
    lines, failed = ["# تقرير تشغيل TEST", ""], 0
    if args.template == "all":
        # a long "all" run is one mixed video, not five long ones
        names = [None] if args.format == "long" else list(TEMPLATES)
    else:
        names = [args.template]
    for name in names:
        try:
            r = pipeline.produce(settings, db, f"{name or 'mixed'}-{args.format}", date.today().isoformat(), out, log,
                                 args.format, name)
            c = r["checks"]
            if r["format"] == "long":  # test downloads only: shrink, so a slow connection can fetch it
                video = out / f"{name or 'mixed'}-{args.format}" / "video.mp4"
                small = video.with_name("small.mp4")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", "scale=640:-2",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-c:a", "aac",
                                "-b:a", "64k", str(small)], check=True)
                small.replace(video)
            lines.append(f"- {name or 'mixed'}: نجح | أسئلة Gemini: {r['ai_questions']} | {r['title']} | {r['type']} | {c['seconds']}ث "
                         f"(مقدمة {c['intro_seconds']}ث) | جودة {c['quality']} | صوت {r['voice_engine']} | لم يُنشر")
        except Exception as exc:
            failed += 1
            log.error("%s: %s", name, exc)
            lines.append(f"- {name}: فشل | {exc}")
    db.close()
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
