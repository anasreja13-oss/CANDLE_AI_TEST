import random

import pytest

from content import challenge_manager as cm
from content import content_validator, idea_generator, script_generator
from content.templates import LEVELLED, TEMPLATE_OF, TEMPLATES
from content.duplicate_detector import fingerprint, normalize


@pytest.mark.parametrize("kind", sorted(TEMPLATE_OF))
def test_hundreds_of_challenges_validate(kind):
    bank, rng = cm.load_bank(), random.Random(5)
    for i in range(400):
        challenge = cm.build(kind, rng, bank, level=i % 5 + 1)
        assert content_validator.validate(challenge, bank) == [], challenge


@pytest.mark.parametrize("kind", ["numbers", "cipher", "quiz", "stroop", "math", "faces", "diff", "sequence", "vanish", "troxler", "word"])
def test_wrong_answer_is_rejected(kind):
    bank = cm.load_bank()
    challenge = cm.build(kind, random.Random(1), bank)
    challenge["answer"] = next(o for o in challenge["options"] if o != challenge["answer"])
    assert content_validator.validate(challenge, bank)


def test_bank_answers_are_unambiguous():
    bank = cm.load_bank()
    for kind in ("quiz", "riddle"):
        assert len({r["question"] for r in bank[kind]}) == len(bank[kind])
        assert len({r["id"] for r in bank[kind]}) == len(bank[kind])


def test_duplicates_are_never_reused(settings):
    seen, ids = set(), set()
    for day in range(1, 29):
        _, _, picked = idea_generator.generate(settings, f"2027-01-{day:02}", seen, ids, fmt="short")
        for ch in picked:
            assert ch["fingerprint"] not in seen
            seen.add(ch["fingerprint"])
            ids.add(ch["data"].get("bank_id"))
    assert normalize("أَهْلاً!") == normalize("اهلا")


def test_exhausted_bank_falls_back(settings):
    ids = {r["id"] for r in cm.load_bank()["riddle"]}
    _, kind, _ = idea_generator.generate({**settings, "challenge_types": ["riddles"]},
                                         "2027-01-02", set(), ids, fmt="short")
    assert kind != "riddle"
    with pytest.raises(RuntimeError):
        idea_generator.generate(settings, "2027-01-02", set(), ids, fmt="short", kind="riddle")


@pytest.mark.parametrize("fmt", ["short", "long"])
def test_script_and_metadata(settings, fmt):
    _, kind, picked = idea_generator.generate(settings, "2027-03-05", set(), set(), fmt=fmt)
    scenes = script_generator.build_scenes(kind, picked, fmt, 6)
    extra = sum("memorize" in c["data"] for c in picked)
    assert len(scenes) >= 1 + 2 * len(picked) + extra
    meta = script_generator.build_metadata(kind, picked, fmt, "2027-03-05")
    assert len(meta["title"]) <= 100 and "SH-20270305" in meta["description"]
    assert fingerprint(picked[0]) == picked[0]["fingerprint"]


@pytest.mark.parametrize("kind", LEVELLED)
def test_difficulty_grows(kind):
    def weight(level):
        data = cm.build(kind, random.Random(3), cm.load_bank(), level=level)["data"]
        return len(data.get("word") or data.get("words") or data.get("numbers") or data.get("left") or data.get("memorize")
                   or range(data.get("rows", 0) * data.get("cols", 0)))
    sizes = [weight(level) for level in range(1, 6)]
    assert sizes == sorted(sizes) and sizes[-1] > sizes[0]
    assert [idea_generator.level_for("2027-01-01", i, 10) for i in range(10)] == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]


def test_rotation_reaches_all_templates(settings):
    used = {TEMPLATE_OF[idea_generator.generate(settings, f"2027-01-{d:02}", set(), set(), fmt="short")[1]]
            for d in range(1, 6)}
    assert used == set(TEMPLATES)


def test_no_question_repeats_inside_a_video(settings):
    for name in TEMPLATES:
        _, _, picked = idea_generator.generate(settings, "2027-01-02", set(), set(), fmt="long", kind=name)
        questions = [c["question"] for c in picked]
        assert len(set(questions)) == len(questions) == settings["long"]["segments"][name], (name, questions)
        assert {TEMPLATE_OF[c["type"]] for c in picked} == {name}


def test_options_only_for_very_hard():
    bank = cm.load_bank()
    for level, shown in ((1, False), (3, False), (4, True), (5, True)):
        challenge = cm.build("math", random.Random(1), bank, level=level)
        challenge["fingerprint"] = "x"
        spoken = script_generator.build_scenes("math", [challenge], "short", 6)[0]["narration"]
        assert challenge["show_options"] is shown and ("الخيارات" in spoken) is shown


@pytest.mark.parametrize("template", [None, "riddles", "detective", "knowledge", "challenges", "words"])
def test_no_question_twice_in_one_video(settings, template):
    for day in range(1, 29):
        _, _, picked = idea_generator.generate(settings, f"2027-02-{day:02}", set(), set(), "long", template)
        questions = [c["question"] for c in picked]
        assert len(set(questions)) == len(questions), questions
        fixed = [c["type"] for c in picked if c["type"] not in ("riddle", "quiz", "case", "word", "arena")]
        assert len(set(fixed)) == len(fixed), fixed


@pytest.mark.parametrize("kind", sorted(TEMPLATE_OF))
def test_every_kind_builds_a_script(kind):
    challenge = cm.build(kind, random.Random(2), cm.load_bank(), level=4)
    challenge["fingerprint"] = "x"
    scenes = script_generator.build_scenes(kind, [challenge], "short", 6)
    assert scenes[-1]["kind"] in ("outro", "outro_card") and script_generator.intro_request(kind, [challenge])["title"]
    assert script_generator.build_metadata(kind, [challenge], "short", "2027-01-01")["title"]


def test_every_arena_mode():
    from content import arena
    for mode in arena.SECONDS:
        challenge = arena.build_topic(random.Random(1), mode, "عنوان")
        scenes = arena.scenes(challenge)
        assert sum(s["kind"] == "stage" for s in scenes) == 4 * arena.PARTS[mode]
        assert arena.SECONDS[mode] == sorted(arena.SECONDS[mode])
        from video import animated
        for scene in scenes:
            assert animated.draw({**scene, "duration": 5}, 2.0, 640, 360).size == (640, 360)


def test_vowelling_cannot_change_words(log):
    from audio.pronunciation import FIXED, same_letters
    assert all(same_letters(a, b) for a, b in FIXED.items())
    assert not same_letters("ركز جيدا", "رَكَضَ")


def test_director_codes_are_validated(settings):
    from content import director

    class Fake:
        def direction(self, questions, *_):
            return {"intro": ["أهلاً|🔥|red|zoom|intro", "x" * 99], "segments": [["جيد|💣|no|no|no", 5]], "outro": "bad"}

    _, kind, picked = idea_generator.generate(settings, "2027-01-02", set(), set(), "long", "knowledge")
    plan = director.direct(picked, Fake())
    assert plan["intro"] == ["أهلاً|🔥|red|zoom|intro"] and plan["outro"] == director.LOCAL["outro"]
    card = director.parse(plan["segments"][0][0])
    assert card == {"text": "جيد", "face": None, "color": "dark", "fx": "pop", "sfx": "transition"}
    scenes = director.weave(script_generator.build_scenes(kind, picked, "long", 10), picked, plan)
    assert sum(s["kind"] == "card" for s in scenes) == 1 + 2 * len(picked) + len(plan["outro"])
