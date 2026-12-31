"""Riddles and knowledge questions from the Gemini API (free-tier models), with the bank as fallback.

Each question is answered a second time by the model without seeing the proposed answer; disagreements and
questions it marks as doubtful are dropped. That lowers the error rate but is NOT a fact check.
"""
import json
import random
import time

import requests

from audio.pronunciation import MARKS, same_letters

from .arena import RULES, SECONDS, build_topic
from .story import WORDS, case_challenge

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
KINDS = {"riddle": "ألغاز ذكاء (منطق، تفكير جانبي، ألغاز لغوية)",
         "quiz": "أسئلة معلومات عامة في مجالات مختلفة (جغرافيا، تاريخ، علوم، فضاء، طبيعة، اختراعات، أدب)"}


class Gemini:
    def __init__(self, key, models, log, avoid=(), session=requests, batch=36):
        self.key, self.models, self.log = key, models, log
        self.avoid, self.session, self.batch = list(avoid)[-80:], session, batch
        self.pool = {}
        self.pause = 30 if session is requests else 0

    def _ask(self, prompt):
        for model in self.models:
            try:
                response = self.session.post(
                    URL.format(model), headers={"x-goog-api-key": self.key}, timeout=90,
                    json={"contents": [{"parts": [{"text": prompt}]}],
                          "generationConfig": {"responseMimeType": "application/json"}})
                if response.status_code == 429:  # free-tier rate limit: wait once, then next model
                    time.sleep(self.pause)
                    response = self.session.post(
                        URL.format(model), headers={"x-goog-api-key": self.key}, timeout=90,
                        json={"contents": [{"parts": [{"text": prompt}]}],
                              "generationConfig": {"responseMimeType": "application/json"}})
                if response.status_code != 200:
                    self.log.warning("Gemini %s: HTTP %s", model, response.status_code)
                    continue
                parts = response.json()["candidates"][0]["content"]["parts"]
                return json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))
            except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as exc:
                self.log.warning("Gemini %s: %s", model, type(exc).__name__)
        return None

    def _fetch(self, kind):
        data = self._ask(
            f"اكتب {self.batch} من {KINDS[kind]} بالعربية الفصحى، متنوعة جداً في الموضوع وطريقة الصياغة. "
            "لكل سؤال إجابة واحدة قطعية لا تتغير مع الزمن، وإجابتان خاطئتان معقولتان. "
            "الصعوبة level من 1 (سهل) إلى 5 (خبير)، ووزعها على المستويات الخمسة. "
            "السؤال أقل من 110 حروف، وكل إجابة أقل من 30 حرفاً. explanation جملة قصيرة أقل من 80 حرفاً. "
            "تجنب هذه الأسئلة السابقة: " + json.dumps(self.avoid, ensure_ascii=False) +
            ' أعد JSON فقط: [{"question":"","answer":"","wrong":["",""],"level":1,"explanation":""}]')
        rows = []
        for row in data if isinstance(data, list) else []:
            try:
                q, a, wrong = row["question"].strip(), row["answer"].strip(), [w.strip() for w in row["wrong"]]
                level = int(row["level"])
                why = str(row.get("explanation", "")).strip()[:90]
            except (KeyError, TypeError, ValueError, AttributeError):
                continue
            if q and a and len(q) <= 120 and len(wrong) == 2 and len({a, *wrong}) == 3 and all(
                    0 < len(o) <= 45 for o in (a, *wrong)) and 1 <= level <= 5 and q not in self.avoid:
                options = [a, *wrong]
                random.shuffle(options)
                rows.append({"question": q, "answer": a, "options": options, "level": level, "explanation": why})
        return self._verified(rows)

    def _verified(self, rows):
        if not rows:
            return []
        blind = [{"i": i, "question": r["question"], "options": r["options"]} for i, r in enumerate(rows)]
        data = self._ask("أنت مدقق صارم. أجب عن كل سؤال مستقلاً. ضع ok=false إذا كان غامضاً أو له أكثر من إجابة "
                         'أو لست متأكداً. أعد JSON فقط: [{"i":0,"answer":"نص الخيار","ok":true}] '
                         + json.dumps(blind, ensure_ascii=False))
        good = set()
        for check in data if isinstance(data, list) else []:
            if isinstance(check, dict) and check.get("ok") is True and isinstance(check.get("i"), int) \
                    and 0 <= check["i"] < len(rows) and check.get("answer") == rows[check["i"]]["answer"]:
                good.add(check["i"])
        return [rows[i] for i in sorted(good)]

    def vowel(self, texts):
        """Add vowel marks to the narration; any line whose letters change is kept as it was."""
        todo = [t for t in texts if t and len(MARKS.findall(t)) < len(t) // 6]
        if not todo:
            return texts
        data = self._ask("شكّل هذه الجمل العربية تشكيلاً كاملاً وصحيحاً نحوياً دون تغيير أي حرف أو كلمة أو ترقيم. "
                         "أعد JSON فقط: مصفوفة نصوص بنفس العدد والترتيب. " + json.dumps(todo, ensure_ascii=False))
        if not isinstance(data, list) or len(data) != len(todo):
            return texts
        fixed = {a: b for a, b in zip(todo, data) if isinstance(b, str) and same_letters(a, b)}
        return [fixed.get(t, t) for t in texts]

    def arena(self):
        """Gemini picks the mode and writes the title and jokes; the modes themselves are fixed and harmless."""
        mode = random.choice(sorted(SECONDS))
        row = self._ask(
            f"قناة تحديات عائلية عربية. التحدي من نوع: {RULES[mode]}. اكتب عنواناً مشوقاً جديداً أقل من 40 حرفاً "
            "دون نسب مئوية أو ادعاءات. " + ("واكتب 8 نكت عائلية قصيرة مرتبة من الأضعف للأقوى، كل واحدة أقل من 110 حروف، "
            "دون سخرية من أشخاص أو فئات. " if mode == "jokes" else "") + "تجنب العناوين: " +
            json.dumps(self.avoid[-30:], ensure_ascii=False) + ' أعد JSON فقط: {"title":"","jokes":[]}')
        try:
            title = row["title"].strip()
            jokes = [j.strip() for j in row.get("jokes") or []]
        except (KeyError, TypeError, AttributeError):
            return None
        if not title or len(title) > 45 or title in self.avoid:
            return None
        if mode == "jokes" and (len(jokes) != 8 or any(not 0 < len(j) <= 130 for j in jokes)):
            return None
        made = build_topic(random.Random(), mode, title, jokes if mode == "jokes" else None)
        made["data"]["source"] = "gemini"
        made["level"] = None
        return made

    def word(self):
        if "word" not in self.pool:
            data = self._ask("اكتب 36 كلمة عربية شائعة (من 3 إلى 7 حروف، اسم مفرد بلا تشكيل) ولكل منها تلميح ذكي أقل من 60 حرفاً "
                             "لا يذكر الكلمة. تجنب هذه التلميحات: " + json.dumps(self.avoid, ensure_ascii=False) +
                             ' أعد JSON فقط: [{"word":"","hint":""}]')
            rows = data if isinstance(data, list) else []
            self.pool["word"] = [(r["word"].strip(), r["hint"].strip()) for r in rows if isinstance(r, dict)
                                 and isinstance(r.get("word"), str) and isinstance(r.get("hint"), str)
                                 and 3 <= len(r["word"].strip()) <= 7 and r["word"].strip().isalpha()
                                 and 0 < len(r["hint"].strip()) <= 80 and r["word"].strip() not in r["hint"]]
        if not self.pool["word"]:
            return None
        answer, hint = self.pool["word"].pop()
        hidden = set(random.sample(range(len(answer)), max(1, len(answer) - 2)))
        others = random.sample([w for w, _ in WORDS if w != answer], 2)
        options = [answer, *others]
        random.shuffle(options)
        return {"question": f"خمّن الكلمة: {hint}", "items": ["؟" if i in hidden else c for i, c in enumerate(answer)],
                "answer": answer, "options": options, "explanation": "", "data": {"word": answer, "source": "gemini"},
                "level": None}

    def direction(self, questions, emoji, colors, effects, sounds):
        return self._ask(
            "أنت مخرج فيديو تحديات عربي مشوق. اكتب شيفرة لكل مشهد صغير بالصيغة text|emoji|color|effect|sound. "
            f"text عبارة قصيرة أقل من 30 حرفاً دون ادعاءات أو نسب، ولا تكشف أي إجابة. emoji واحد من: {emoji} . "
            f"color من: {', '.join(colors)}. effect من: {', '.join(effects)}. sound من: {', '.join(sounds)}. "
            f"اكتب للمقدمة 3 مشاهد، ولكل سؤال من الأسئلة التالية وعددها {len(questions)} مشهدين [قبله، بعده] بعبارات متنوعة، "
            'وللخاتمة مشهدين. أعد JSON فقط: {"intro":[""],"segments":[["",""]],"outro":[""]} ' +
            json.dumps(questions, ensure_ascii=False))

    def case(self):
        row = self._ask(
            "اكتب لغزاً بوليسياً أصلياً بالعربية الفصحى، مناسباً للعائلة دون عنف. ثلاثة مشتبه بهم، واحد فقط "
            "تناقض أقواله حقيقة مذكورة صراحة في setup. يجب أن يكفي النص وحده للحل. setup أقل من 100 حرف، "
            "وكل قول أقل من 55 حرفاً، وexplanation أقل من 70. تجنب هذه: " + json.dumps(self.avoid, ensure_ascii=False) +
            ' أعد JSON فقط: {"title":"","setup":"","suspects":[{"name":"","statement":""}],"culprit":0,"explanation":""}')
        try:
            suspects = [(s["name"].strip(), s["statement"].strip()) for s in row["suspects"]]
            title, setup, why = row["title"].strip(), row["setup"].strip(), row["explanation"].strip()
            culprit = int(row["culprit"])
        except (KeyError, TypeError, ValueError, AttributeError):
            return None
        if len(suspects) != 3 or len({n for n, _ in suspects}) != 3 or culprit not in (0, 1, 2) or len(title) > 30 \
                or len(setup) > 120 or len(why) > 90 or any(len(n) > 30 or len(t) > 70 for n, t in suspects):
            return None
        check = self._ask("أنت محقق صارم. حدد الكاذب (رقم 0 أو 1 أو 2). ok=false إن لم يكف النص أو أمكن حلان. "
                          'أعد JSON فقط: {"culprit":0,"ok":true} ' + json.dumps([setup, suspects], ensure_ascii=False))
        if not (isinstance(check, dict) and check.get("ok") is True and check.get("culprit") == culprit):
            return None
        made = case_challenge(("gemini", title, setup, suspects, culprit, why))
        made["data"]["source"] = "gemini"
        made["level"] = None
        return made

    def challenge(self, kind, level):
        """The unused verified question closest to the wanted level, or None."""
        if kind == "arena":
            return self.arena()
        if kind == "word":
            return self.word()
        if kind == "case":
            return self.case()
        if kind not in KINDS:
            return None
        if kind not in self.pool:
            self.pool[kind] = self._fetch(kind)
            self.log.info("Gemini: %d سؤال مقبول من نوع %s", len(self.pool[kind]), kind)
        if not self.pool[kind]:
            return None
        row = min(self.pool[kind], key=lambda r: abs(r["level"] - level))
        self.pool[kind].remove(row)
        return {"question": row["question"], "items": [], "answer": row["answer"], "options": row["options"],
                "explanation": row["explanation"], "data": {"source": "gemini"}, "level": row["level"]}
