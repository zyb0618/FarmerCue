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

    def test_prop_links_use_shot_order_and_field_specific_history(self):
        plan = review.shotmarkers.timeline([("a", "0-1秒 一\n1-2秒 二"), ("b", "0-1秒 三")], 24)
        report = dict(review=[], duration=3, errors=[], aspect="16/9")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            # A spreadsheet sorted by character can put shots out of order.
            paths = [root / subdir / "同名.csv" for subdir in ("A", "B")]
            for path, rows in zip(paths, [
                "02,<甲>,刀&剑,,2,数量\n01,<甲>,刀&剑,右,1,",
                "01,<甲>,刀&剑,左,1,",
            ]):
                path.parent.mkdir()
                path.write_text("镜号,人物,道具,手,数量,主动变化\n" + rows, encoding="utf-8-sig")
            changes = review.prop_changes(plan, paths)
            page = review.render("test", plan, report, changes)
            self.assertIn("&lt;甲&gt; 刀&amp;剑 手 右→左", page)
            self.assertNotIn("<甲>", page)
            self.assertNotIn(str(root), page)
            self.assertIn('data-t="0.979167">1.1 尾帧', page)
            self.assertIn('data-t="1.979167">1.2 尾帧', page)
            self.assertEqual(page.count('data-t="2.020833">2.1 首帧'), 2)
            self.assertIn("道具记录有 2 项变化", page)
            self.assertNotIn("道具记录", review.render("test", plan, report))

    def test_reject_ambiguous_or_unknown_ledger_shots(self):
        plan = review.shotmarkers.timeline([("a", "0-1秒 出招")], 24)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.csv"
            with self.assertRaisesRegex(ValueError, "每段"):
                review.prop_changes(plan, [path, path])
            for rows in ["0,甲,刀,左,1,", "2,甲,刀,左,1,", "A,甲,刀,左,1,",
                         "01,甲,刀,左,1,\n1,甲,刀,右,1,"]:
                with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "ledger.csv"):
                    path.write_text("镜号,人物,道具,手,数量,主动变化\n" + rows, encoding="utf-8")
                    review.prop_changes(plan, [path])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_prop_review_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            movie, script, out = root / "cut.mp4", root / "a.txt", root / "review.html"
            script.write_text("0-0.5秒 第一镜", encoding="utf-8")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=black:size=160x90:rate=24:d=1", "-c:v", "mpeg4", str(movie)],
                           check=True, timeout=20)
            a, b = root / "a.csv", root / "b.csv"
            for path, hand in [(a, "右"), (b, "左")]:
                path.write_text(f"镜号,人物,道具,手,数量,主动变化\n01,甲,刀,{hand},1,", encoding="utf-8")
            cmd = [sys.executable, review.__file__, movie, script, script, "--output", out, "--ledger", a]
            self.assertEqual(subprocess.run(cmd, capture_output=True, timeout=20).returncode, 2)
            self.assertFalse(out.exists())
            run = subprocess.run([*cmd, "--ledger", b], capture_output=True, timeout=20)
            self.assertEqual(run.returncode, 0, run.stderr)
            page = out.read_text(encoding="utf-8")
            self.assertIn("甲 刀 手 右→左", page)
            self.assertIn("黑场 0.50s", page)
