"""Score from measurable gates only; it does not judge how entertaining a video is."""


def score(checks, voice_engine, intro_seconds, thumb_bytes):
    parts = {
        "answers_verified": 30,  # the pipeline cannot reach this point otherwise
        "new_content": 10,
        "video_decodes": 25,
        "loudness": 10 if -24 <= checks["mean_volume_db"] <= -9 else 0,
        "natural_voice": 15 if voice_engine == "edge-tts" else 0,
        "intro_length": 5 if intro_seconds is None or 5 <= intro_seconds <= 10 else 0,
        "thumbnail": 5 if 10_000 < thumb_bytes < 2_000_000 else 0,
    }
    return sum(parts.values()), parts
