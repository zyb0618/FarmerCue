import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import reviewcut as review


class Review(unittest.TestCase):
    def test_half_open_boundary(self):
        cue = {"start": 1, "end": 2}
        self.assertFalse(review.overlaps(cue, 0, 1))
        self.assertTrue(review.overlaps(cue, 1, 2))
        self.assertFalse(review.overlaps(cue, 2, 3))

    def test_cross_cut_and_script_escaping(self):
        plan = review.shotmarkers.timeline([("甲&乙", "0-1秒 </td><script>BAD\n1-2秒 切")], 24)
        report = dict(review=[dict(kind="freeze", start=0.7, end=2.5)],
                      duration=2.5, errors=["时长偏差"], aspect="16/9")
        page = review.render("<片名>", plan, report)
        self.assertNotIn("<script>BAD", page)
        self.assertIn("甲&amp;乙", page)
        self.assertIn("停帧 0.70s", page)
        self.assertIn("停帧 1.00s", page)
        self.assertIn("分镜之后", page)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_real_review_page_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            movie, script, out = root / "cut.mp4", root / "剧本.txt", root / "report.html"
            script.write_text("0-0.5秒 起手\n0.5至1秒 收势", encoding="utf-8-sig")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=black:size=160x90:rate=24:d=1", "-c:v", "mpeg4", str(movie)],
                           check=True, timeout=20)
            cmd = [sys.executable, review.__file__, str(movie), str(script), "--output", str(out)]
            first = subprocess.run(cmd + ["--audio", "required"], capture_output=True, timeout=20)
            self.assertEqual(first.returncode, 1, first.stderr)
            before = out.read_text(encoding="utf-8")
            for needle in ["缺少音轨", "黑场 0.50s", "收势"]:
                self.assertIn(needle, before)
            self.assertNotIn(str(root), before)
            self.assertEqual(subprocess.run(cmd, capture_output=True, timeout=20).returncode, 2)
            self.assertEqual(out.read_text(encoding="utf-8"), before)
