"""Three opening styles per template. A style is data, so adding one needs no renderer change."""
STYLES = {
    "riddles": {"candlelight": ("fade", 0.0), "whisper": ("zoom", 0.0), "scroll": ("rise", 0.0)},
    "knowledge": {"quiz_show": ("zoom", 1.0), "cards": ("slide", 0.6), "spotlight": ("fade", 1.0)},
    "challenges": {"countdown_hit": ("zoom", 1.6), "shake": ("shake", 1.2), "rush": ("slide", 1.6)},
    "observation": {"pop": ("zoom", 1.4), "sweep": ("slide", 1.4), "confetti": ("rise", 1.8)},
    "memory": {"focus": ("fade", 0.3), "pulse": ("zoom", 0.3), "grid": ("rise", 0.5)},
}
