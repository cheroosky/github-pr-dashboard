import json
import unittest
from pathlib import Path

from dashboard import classify, render


class Dashboard(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path(__file__).with_name("sample.json").read_text())

    def test_groups(self):
        self.assertEqual(
            [classify(r)[0] for r in self.rows],
            ["Needs work", "Awaiting review", "Merged"],
        )

    def test_escape(self):
        self.rows[0]["title"] = "<img>"
        self.assertIn("&lt;img&gt;", render("user", self.rows))

    def test_safety(self):
        self.rows[0]["url"] = "javascript:alert(1)"
        with self.assertRaises(ValueError):
            render("user", self.rows)

    def test_no_checks(self):
        self.rows[0]["commits"]["nodes"] = []
        self.assertEqual(classify(self.rows[0])[-1], "Unknown")

    def test_empty(self):
        self.assertIn("No matching", render("user", []))
