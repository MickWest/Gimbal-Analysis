"""Verify the Gimbal response index and the question-first format offline."""
import csv
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
    from ReaderLinks import article


def check_response(text):
    title, _, rest = text.strip().partition("\n")
    if not title.startswith("# ") or not rest.strip().startswith(("## Question\n", "## Objection\n")):
        raise ValueError("Put the question or objection immediately below the title")
    sections = re.split(r"^## (.+)$", rest, flags=re.M)
    headings, bodies = sections[1::2], sections[2::2]
    if headings[1:2] != ["Answer"] or headings[-1] != "Outcome":
        raise ValueError("Give the answer next and the outcome last")
    if any(not body.strip() for body in bodies) or len(set(headings)) != len(headings):
        raise ValueError("Missing or repeated section")
    if not re.search(r"\b(Draft|Internally checked|Independently checked)\b", bodies[-1]):
        raise ValueError("Missing review status")


class Responses(unittest.TestCase):
    def test_registered_articles(self):
        index = (ROOT / "Responses.md").read_text()
        entries = re.findall(r"^\| \[(Q\d+)\]\(([^)]+\.md)\) \|", index, re.M)
        self.assertTrue(entries)
        paths = {path for _, path in entries}
        self.assertEqual(len(paths), len(entries))
        self.assertEqual(len({key for key, _ in entries}), len(entries))
        home = (ROOT / "README.md").read_text()
        intro, rest = home.split("## Site map\n")
        site_map, challenges = rest.split("## Challenges and answers\n")
        self.assertIn("](#challenges-and-answers)", intro)
        self.assertIn("](#site-map)", intro)
        for path in paths:
            self.assertIn(f"]({path})", challenges, "List every dated reply in the README")
            with self.subTest(path=path):
                check_response(article(path, (ROOT / path).read_text()))
        for line in (ROOT / "Files.sha256").read_text().splitlines():
            path = line.split("  ", 1)[1]
            if path.endswith((".md", ".html")) and not path.startswith(".") and path not in {
                    "README.md", "Claims/scripts/viewer.html"}:
                self.assertIn(f"]({path})", site_map + challenges, "Page missing from README navigation")
            if not path.endswith(".md"):
                continue
            text = (ROOT / path).read_text()
            if re.search(r"^## (Question|Objection)$", text, re.M) and "\n## Answer\n" in text:
                self.assertIn(path, paths, "Register the response in Responses.md")

    def test_reject_incomplete_reply(self):
        text = "# Title\n## Question\nWhy?\n## Answer\nBecause.\n## Outcome\nDraft"
        check_response(text)
        check_response(text.replace("Question", "Objection"))
        for bad in (text.replace("Why?", ""), text.replace("## Question", "Summary\n## Question"),
                    text.replace("## Answer", "## Discussion"), text.replace("Draft", "Unknown")):
            with self.assertRaises(ValueError):
                check_response(bad)

    def test_twenty_seconds(self):
        with (ROOT / "Claims/data/orientation_paths.csv").open(newline="") as f:
            points = {(r["method"], int(r["frame"])): float(r["y_px"]) for r in csv.DictReader(f)}
        for law, middle, end in (("additive", .3534064, .3612047), ("projected", .0411780, .0345093)):
            for frame, expected in ((600, middle), (1030, end)):
                change = points[law, frame] - points[law, 0]
                self.assertAlmostEqual(change * .35 / 428, expected, delta=1e-7)
        with (ROOT / "Studies/Katana/results/streaks.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(r["frame"]) for r in rows], list(range(0, 1031, 5)))
        self.assertEqual(sum(abs(float(r["projected_residual"])) < abs(float(r["additive_residual"]))
                             for r in rows[:100]), 89)
        self.assertAlmostEqual(float(rows[120]["streak_drop"]), .070223, places=6)
