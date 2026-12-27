"""Three opening styles per template. A style is data, so adding one needs no renderer change."""
STYLES = {
    "riddles": {"candlelight": ("fade", 0.0), "whisper": ("zoom", 0.0), "scroll": ("rise", 0.0)},
    "knowledge": {"quiz_show": ("zoom", 1.0), "cards": ("slide", 0.6), "spotlight": ("fade", 1.0)},
    "challenges": {"countdown_hit": ("zoom", 1.6), "shake": ("shake", 1.2), "rush": ("slide", 1.6)},
    "detective": {"night": ("fade", 0.2), "clue": ("slide", 0.8), "alarm": ("shake", 1.0)},
    "words": {"letters": ("rise", 1.2), "pop": ("zoom", 1.2), "sweep": ("slide", 1.2)},
}
