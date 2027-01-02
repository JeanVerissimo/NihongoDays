import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import content  # noqa: E402


class ContentTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copytree(content.CONTENT, self.root, dirs_exist_ok=True)

    def change(self, name: str, edit) -> list[str]:
        path = self.root / name
        path.parent.mkdir(exist_ok=True)
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        edit(data)
        path.write_text(json.dumps(data), encoding="utf-8")
        return content.check_content(self.root)

    def assertProblem(self, errors: list[str], text: str):
        self.assertTrue(any(text in error for error in errors), errors)

    def test_game_content_is_complete(self):
        self.assertEqual(content.check_content(content.CONTENT), [])

    def test_missing_texts(self):
        self.assertProblem(self.change("languages/en/day_01.json", lambda d: d.pop("d01.a01")), "d01.a01 has no English")
        self.assertProblem(self.change("japanese/day_01.json", lambda d: d.pop("d01.a02")), "d01.a02 has no Japanese")
        self.assertProblem(self.change("languages/en/expressions.json", lambda d: d.pop("hint.hai")), "hai has no English hint")

    def test_unused_line(self):
        errors = self.change("japanese/day_01.json", lambda d: d.update({"d01.x": {"text": "あ"}}))
        self.assertProblem(errors, "d01.x is never used")

    def test_broken_steps(self):
        def edit(day):
            arrival, mei = day["conversations"]["d01.arrival"], day["conversations"]["d01.mei"]
            day["goals"][0]["goal"] = "nothing"
            day["goals"][1]["talk"] = "d01.mei"
            arrival[0]["face"] = "bored"
            arrival[3]["move"] = "dance"
            mei[1]["right"] = "hai"
            mei[3]["answers"].append("sayounara")
        errors = self.change("days/day_01.json", edit)
        for text in ("nothing has no English", "nobody in school.courtyard has", "unknown face bored", "no movement dance", "hai is not one of the answers", "sayounara is not an expression"):
            self.assertProblem(errors, text)

    def test_new_language(self):
        self.change("languages/languages.json", lambda d: d.update({"pt-BR": "Português"}))
        errors = self.change("languages/pt-BR/interface.json", lambda d: d.update({
            "door.go": "Ir para: {lugar}", "pause.title": {"girl": "x"}, "extra": "x"}))
        for text in ("pt-BR: d01.a01 is missing", "door.go needs the same", "pause.title needs a neutral", "extra does not exist"):
            self.assertProblem(errors, text)

    def test_double_keys(self):
        path = self.root / "people.json"
        path.write_text('{"a": 1, "a": 2}', encoding="utf-8")
        with self.assertRaises(ValueError):
            content.check_content(self.root)


if __name__ == "__main__":
    unittest.main()
