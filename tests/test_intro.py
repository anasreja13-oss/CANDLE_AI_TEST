import json
import subprocess

import pytest

from content.templates import TEMPLATES
from intro_generator import challenge_intro_generator as intro
from intro_generator.intro_templates import STYLES
from test_media import fake_audio


class Tone:
    def narrate(self, texts, folder):
        folder.mkdir(parents=True, exist_ok=True)
        fake_audio(folder / "0.wav", 2.0)
        return [folder / "0.wav"], "test-tone"


def request(template, width, height, style="auto"):
    return {"template": template, "kind": TEMPLATES[template]["kinds"][0], "title": "عنوان التحدي", "hook": "هل أنت مستعد؟",
            "rules": TEMPLATES[template]["rules"], "level": None, "seed": "s", "width": width, "height": height,
            "fps": 12, "duration_seconds": 5, "style": style}


@pytest.mark.parametrize("template", list(TEMPLATES))
@pytest.mark.parametrize("size", [(360, 640), (640, 360)])
def test_intro_renders_in_both_formats(template, size, tmp_path, settings, log):
    result = intro.generate(request(template, *size), tmp_path, log, settings["voice"], settings["audio"],
                            settings["export"], Tone())
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", result["video"]]))
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    assert (video["width"], video["height"]) == size and 5 <= result["duration"] <= 10
    assert result["style"] in STYLES[template]


def test_intro_rejects_bad_input(tmp_path, settings, log):
    with pytest.raises(ValueError):
        intro.generate({}, tmp_path, log, settings["voice"], settings["audio"], settings["export"])
    with pytest.raises(ValueError):
        intro.choose_style(request("memory", 1, 1, "nope"))
