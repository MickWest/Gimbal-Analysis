"""Check the review record and what the verification commands may change."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
    import verify


class ReviewRecord(unittest.TestCase):
    def test_each_finding_has_its_own_response_and_link(self):
        review = (ROOT / "verification/FullReview.md").read_text(encoding="utf-8")
        expected = [f"{role} {i}" for role, n in (("Replication", 6), ("Referee", 7), ("Reader", 12))
                    for i in range(1, n+1)]
        rows = re.findall(r"^\| \*\*((?:Replication|Referee|Reader) \d+)\.\*\* [^|\n]+\| ([^|\n]+)\|$",
                          review, re.MULTILINE)
        self.assertCountEqual([label for label, _ in rows], expected)
        for label, response in rows:
            self.assertRegex(response, r"\[[^\]]+\]\([^)]+\)", label)


class VerifyIntegrity(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.source = self.root / "input.csv"
        self.source.write_bytes(b"sample,123\n")
        self.manifest = self.root / "Files.sha256"
        self.write_manifest()
        for target, name, result in [(verify, "evidence", 0), (verify, "links", 0),
                                     (verify.media, "load", []), (verify.media, "process", 0)]:
            self.enterContext(patch.object(target, name, return_value=result))
        self.enterContext(redirect_stdout(StringIO()))

    def write_manifest(self):
        digest = sha256(self.source.read_bytes()).hexdigest()
        self.manifest.write_text(f"{digest}  input.csv\n")

    def test_reject_changed_input_even_if_another_script_would_restore_it(self):
        def change(*args, **kwargs):
            self.source.write_bytes(b"modified" if run.call_count == 1 else b"sample,123\n")

        with patch.object(verify.subprocess, "run", side_effect=change) as run:
            with self.assertRaisesRegex(ValueError, "compare.py changed input.csv"):
                verify.verify(self.root, recompute=True)
            self.assertEqual(run.call_count, 1)

    def test_reject_replaced_manifest(self):
        def replace(*args, **kwargs):
            self.source.write_bytes(b"modified")
            self.write_manifest()
        with patch.object(verify.subprocess, "run", side_effect=replace):
            with self.assertRaisesRegex(ValueError, "changed Files.sha256"):
                verify.verify(self.root, full=True)

    def test_accept_separate_output(self):
        rec = self.root / "Studies/Reconstruction"
        (rec / "results").mkdir(parents=True)
        for filename in ("comparison.json", "pairs.csv"):
            (rec / "results" / filename).write_bytes(b"reference")

        def generate(*args, cwd, **kwargs):
            if cwd == rec:
                (rec / "out").mkdir()
                for path in (rec / "results").iterdir():
                    (rec / "out" / path.name).write_bytes(path.read_bytes())

        with patch.object(verify.subprocess, "run", side_effect=generate) as run:
            verify.verify(self.root, recompute=True)
            self.assertEqual(run.call_count, 3)
