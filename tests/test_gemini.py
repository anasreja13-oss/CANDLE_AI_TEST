import json

from content import idea_generator
from content.gemini_provider import Gemini

ROWS = [{"question": f"سؤال رقم {i}؟", "answer": "صح", "wrong": ["خطأ", "ربما"], "level": i % 5 + 1,
         "explanation": "شرح"} for i in range(12)]


class Fake:
    """Generation call, then a checker that rejects question 0."""
    def __init__(self, status=200):
        self.status, self.calls = status, 0

    def post(self, url, **kw):
        self.calls += 1
        checking = "مدقق" in kw["json"]["contents"][0]["parts"][0]["text"]
        data = [{"i": i, "answer": "صح", "ok": i != 0} for i in range(12)] if checking else ROWS
        body = {"candidates": [{"content": {"parts": [{"text": json.dumps(data, ensure_ascii=False)}]}}]}
        return type("R", (), {"status_code": self.status, "json": lambda _: body})()


def test_only_verified_questions_are_used(log):
    provider = Gemini("k", ["m"], log, session=Fake())
    questions = {provider.challenge("quiz", 1)["question"] for _ in range(11)}
    assert "سؤال رقم 0؟" not in questions and len(questions) == 11 and provider.challenge("quiz", 1) is None


def test_bank_is_used_when_gemini_fails(settings, log):
    provider = Gemini("k", ["a", "b"], log, session=Fake(429))
    _, _, picked = idea_generator.generate(settings, "2027-01-02", set(), set(), "short", "quiz", ai=provider.challenge)
    assert "bank_id" in picked[0]["data"]


def test_gemini_question_reaches_the_video_plan(settings, log):
    provider = Gemini("k", ["m"], log, session=Fake())
    _, _, picked = idea_generator.generate(settings, "2027-01-02", set(), set(), "short", "quiz", ai=provider.challenge)
    assert picked[0]["data"] == {"source": "gemini"}
