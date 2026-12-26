"""SRT file timed from the same timeline that drives the audio."""


def _stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def write_srt(entries, path):
    """entries: (start, end, text)."""
    blocks = [f"{i}\n{_stamp(a)} --> {_stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(entries, 1)]
    path.write_text("\n".join(blocks), encoding="utf-8")
