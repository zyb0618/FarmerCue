import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from tools import reviewcut as review


def make_middle_black(movie, codec):
    # Only frames [14, 19) are black.
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc2=size=160x90:rate=24:d=1,"
                    "drawbox=color=black:t=fill:enable='between(n,14,18)'",
                    "-c:v", codec, str(movie)], check=True, timeout=20)


class Review(unittest.TestCase):
    def test_half_open_boundary(self):
        cue = {"start": 1, "end": 2}
        self.assertFalse(review.overlaps(cue, 0, 1))
        self.assertTrue(review.overlaps(cue, 1, 2))
        self.assertFalse(review.overlaps(cue, 2, 3))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_aac_padding_does_not_extend_silence(self):
        plan = review.shotmarkers.timeline([("A", "0-1秒 渡船靠岸")], 24)
        # Just under the silence threshold, exactly one shot, and a genuine tail.
        for length, expected in [(0.499, []), (1, [1]), (2, [2])]:
            with self.subTest(length=length), tempfile.TemporaryDirectory() as folder:
                movie = Path(folder) / "cut.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                "testsrc2=size=160x90:rate=24:d=1", "-f", "lavfi", "-i",
                                f"anullsrc=channel_layout=mono:sample_rate=48000:d={length}",
                                "-c:v", "mpeg4", "-c:a", "aac", str(movie)], check=True, timeout=20)
                info = review.cutcheck.probe(movie)
                report = review.cutcheck.inspect(info)
                report["review"] = review.cutcheck.scan(movie, info, report)
                silence = [cue["end"] for cue in report["review"] if cue["kind"] == "silence"]
                self.assertEqual(silence, expected)
                page = review.render(movie.name, plan, report)
                self.assertEqual("静音 · 分镜之后" in page, length > 1)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_black_frames_at_both_cuts_only_flag_middle_shot(self):
        with tempfile.TemporaryDirectory() as folder:
            movie = Path(folder) / "cut.mp4"
            make_middle_black(movie, "mpeg4")
            info = review.cutcheck.probe(movie)
            report = review.cutcheck.inspect(info)
            report["review"] = review.cutcheck.scan(movie, info, report)
            plan = review.shotmarkers.timeline([("A", "0-0.58秒 前\n0.58-0.79秒 中\n0.79-1秒 后")], 24)
            page = review.render("cut.mp4", plan, report)
            rows = page.split("<tbody>")[1].split("</tbody>")[0].split("<tr>")[1:]
            self.assertEqual(["黑场" in row for row in rows], [False, True, False])

    def test_rounded_freeze_end_and_subframe_audio(self):
        plan = review.shotmarkers.timeline([("A", "0-0.58秒 前\n0.58-0.79秒 中")], 24)
        report = dict(review=[dict(kind="freeze", start=0.583333, end=0.791667),
                              dict(kind="silence", start=0.583333, end=0.7),
                              dict(kind="black", start=13 / 24, end=15 / 24)],
                      duration=19 / 24, errors=[], aspect="16/9")
        page = review.render("cut.mp4", plan, report)
        self.assertNotIn("停帧 · 分镜之后", page)
        self.assertEqual(page.count(">停帧 "), 1)
        self.assertEqual(page.count(">静音 "), 2)
        self.assertEqual(page.count(">黑场 "), 2)
        self.assertEqual(report["review"][0]["start"], 0.583333)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_millisecond_video_clock_at_both_cuts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            movie, script, output = root / "cut.mkv", root / "shots.txt", root / "review.html"
            script.write_text("0-0.58秒 前\n0.58-0.79秒 中\n0.79-1秒 后", encoding="utf-8")
            # Matroska stores frames 14 and 19 at 583 and 792 milliseconds.
            make_middle_black(movie, "ffv1")
            subprocess.run([sys.executable, review.__file__, movie, script, "--output", output],
                           capture_output=True, check=True, timeout=20)
            page = output.read_text(encoding="utf-8")
            rows = page.split("<tbody>")[1].split("</tbody>")[0].split("<tr>")[1:]
            self.assertEqual(["黑场" in row for row in rows], [False, True, False])
            self.assertIn('data-t="0.604167">黑场 0.58s', rows[1])
            self.assertIn('data-t="0.812500">0.79s', rows[2])

    def test_millisecond_alignment_respects_clock_and_audio(self):
        plan = review.shotmarkers.timeline([("A", "0-0.58秒 前\n0.58-0.79秒 中\n0.79-1秒 后")], 24)
        report = dict(review=[dict(kind="freeze", start=0.583, end=0.792),
                              dict(kind="black", start=0.582, end=0.793),
                              dict(kind="silence", start=0.5, end=0.792)],
                      duration=1, errors=[], aspect="16/9", time_base="1/1000")
        page = review.render("cut.webm", plan, report)
        self.assertEqual(page.count(">停帧 "), 1)
        self.assertEqual(page.count(">黑场 "), 3)
        self.assertEqual(page.count(">静音 "), 3)
        self.assertIn('data-t="0.500000">静音 0.50s', page)
        self.assertIn('data-t="0.582000">黑场 0.58s', page)
        report["time_base"] = "1/90000"
        self.assertEqual(review.render("cut.mp4", plan, report).count(">停帧 "), 3)

    def test_fractional_rate_only_restores_matching_frame_times(self):
        rate = Fraction(30000, 1001)
        cue = dict(kind="freeze", start=0.0333667, end=None)
        aligned = review.align_video_cue(cue, rate)
        self.assertEqual(aligned["start"], float(1 / rate))
        self.assertIsNone(aligned["end"])
        off_grid = dict(kind="black", start=0.033367, end=0.12)
        self.assertEqual(review.align_video_cue(off_grid, rate), off_grid)

    def test_clock_distinguishes_neighboring_ticks_at_fractional_rate(self):
        rate, tick = Fraction(24000, 1001), Fraction(1, 90000)
        # Frame 27 is at tick 101351.25. The *next* tick prints the same
        # six significant digits as the nominal frame time, not the stored PTS.
        cue = dict(kind="freeze", start=1.12612, end=1.12613)
        aligned = review.align_video_cue(cue, rate, tick)
        self.assertEqual(aligned["start"], float(27 / rate))
        self.assertEqual(aligned["end"], cue["end"])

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
