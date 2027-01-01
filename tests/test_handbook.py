"""Build the handbook in isolation so failed builds cannot affect the checkout."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class HandbookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.builder = self.root / "tools/build_handbook.py"
        self.builder.parent.mkdir()
        shutil.copyfile(ROOT / "tools/build_handbook.py", self.builder)
        shutil.copytree(ROOT / "skills", self.root / "skills")
        self.output = self.root / "ShotSpeak.md"
        self.output.write_bytes(b"previous build")

    def assert_rejected(self, name, text):
        source = self.root / "skills" / name / "SKILL.md"
        source.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(self.builder)],
            cwd=self.root, capture_output=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(name.encode(), result.stderr)
        self.assertEqual(self.output.read_bytes(), b"previous build")

    def test_invalid_title_and_unanchored_front_matter(self):
        name = "shotspeak-story"
        text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        for bad in (
            text.replace("\n# ", "\n", 1),
            text.replace("\n# ", "\n## ", 1),
            "discarded content\n" + text,
            text.replace("\n---\n", "suffix---\n", 1),
        ):
            with self.subTest(prefix=bad[:32]):
                self.assert_rejected(name, bad)

    def test_bom_and_crlf_produce_identical_handbook(self):
        source = self.root / "skills/shotspeak-story/SKILL.md"
        text = source.read_text(encoding="utf-8")
        source.write_bytes(text.replace("\n", "\r\n").encode("utf-8-sig"))
        subprocess.run([sys.executable, str(self.builder)], check=True, timeout=30)
        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            (ROOT / "ShotSpeak.md").read_text(encoding="utf-8"),
        )

    def test_review_rubric_cannot_be_removed(self):
        name = "shotspeak-review"
        text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        start = text.index("### 45 秒选片评分 ")
        end = text.index("\n\n## ", start)
        self.assert_rejected(name, text[:start] + text[end:])

    def test_director_rubric_must_be_unique(self):
        name = "shotspeak"
        text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        start = text.index("### 45 秒选片评分 ")
        end = text.index("\n\n## ", start)
        self.assert_rejected(name, text + "\n\n" + text[start:end])
