"""Checks for the evaluation script itself; no network access."""
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))
import olc
import app


class EvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db = patch.object(app, "DB", Path(cls.tmp.name) / "eval.sqlite3")
        cls.db.start()
        app.initialize_db()
        cls.ids = {w["name"]: w["id"] for w in app.workspaces()}
        cls.questions = olc.load_questions()

    @classmethod
    def tearDownClass(cls):
        cls.db.stop()
        cls.tmp.cleanup()

    def test_question_set_shape_and_gold_sql(self):
        self.assertEqual(Counter(q["zorluk"] for q in self.questions), {"kolay": 16, "orta": 16, "zor": 16, "yanitlanamaz": 6})
        self.assertEqual(len({q["id"] for q in self.questions}), 54)
        for q in self.questions:
            with self.subTest(q["id"]):
                self.assertEqual(q["sql"] is None, q["zorluk"] == "yanitlanamaz")
                if q["sql"]:
                    self.assertTrue(olc.gold_rows(q, self.ids[q["alan"]]))

    def test_comparison_rules(self):
        gold = [("A", 1), ("B", 2)]
        self.assertTrue(olc.same_result(gold, [(2, "x", "B"), (1, "y", "A")]))
        self.assertFalse(olc.same_result(gold, [("A", 2), ("B", 1)]))
        self.assertFalse(olc.same_result(gold, [("A", 1)]))
        self.assertFalse(olc.same_result(gold, [("B", 2), ("A", 1)], ordered=True))
        self.assertFalse(olc.same_result([(1,)], [(1, "row")], exact_width=True))

    def test_llm_outcomes_are_classified(self):
        item = next(q for q in self.questions if q["id"] == "kolay-01")
        unknown = next(q for q in self.questions if q["id"] == "yanitlanamaz-01")
        wid = self.ids["Öğrenciler"]
        table = app.catalog(wid)[0]["table_name"]
        cases = [(item, f'SELECT COUNT(*) AS n FROM "{table}"', "dogru"), (item, f'SELECT MAX(grade) FROM "{table}"', "yanlis"),
                 (item, "CANNOT_ANSWER", "red"), (item, f'SELECT yok FROM "{table}"', "hata"), (item, "DROP TABLE x", "hata"),
                 (unknown, "CANNOT_ANSWER", "red"), (unknown, f'SELECT AVG(grade) FROM "{table}"', "yanlis")]
        for question, answer, expected in cases:
            with self.subTest(answer=answer), patch.object(app, "model_completion", return_value=answer):
                self.assertEqual(olc.judge(question, wid, "llm")["sonuc"], expected)

    def test_demo_mode_never_answers_wrongly_on_any_set(self):
        for path in sorted(olc.HERE.glob("sorular*.json")):
            outcomes = Counter(olc.judge(q, self.ids[q["alan"]], "demo")["sonuc"] for q in olc.load_questions(path.stem))
            with self.subTest(path.stem):
                self.assertEqual((outcomes["yanlis"], outcomes["hata"]), (0, 0))


if __name__ == "__main__":
    unittest.main()
