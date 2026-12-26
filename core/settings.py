"""Loads and validates config/settings.json (the single place for options)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPES = ("riddles", "knowledge", "challenges", "observation", "memory")


class SettingsError(ValueError):
    pass


def load_settings(path=None):
    path = Path(path or ROOT / "config" / "settings.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SettingsError(f"تعذرت قراءة الإعدادات {path.name}: {exc}") from exc
    validate(data)
    return data


def validate(s):
    errors = []
    if s.get("video_type") not in ("auto", "short", "long"):
        errors.append("video_type يجب أن يكون auto أو short أو long")
    types = s.get("challenge_types") or []
    if not types or any(t not in TYPES for t in types):
        errors.append(f"challenge_types يقبل فقط: {', '.join(TYPES)}")
    for kind in ("short", "long"):
        block = s.get(kind, {})
        if not 1 <= block.get("questions", 0) <= 30:
            errors.append(f"{kind}.questions بين 1 و30")
        if not 3 <= block.get("think_seconds", 0) <= 30:
            errors.append(f"{kind}.think_seconds بين 3 و30")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", s.get("schedule", {}).get("publish_time", "")):
        errors.append("schedule.publish_time بصيغة HH:MM")
    intro = s.get("intro", {})
    if not 5 <= intro.get("duration_seconds", 0) <= 10:
        errors.append("intro.duration_seconds بين 5 و10")
    if not 0 <= s.get("min_quality_score", -1) <= 100:
        errors.append("min_quality_score بين 0 و100")
    if errors:
        raise SettingsError("إعدادات غير صالحة: " + " | ".join(errors))
