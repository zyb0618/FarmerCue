import json
import shutil
import subprocess
import unittest

from tools.shotmarkers import ffmetadata, timeline


class Markers(unittest.TestCase):
    def test_clip_restart_and_multiline(self):
        a = "【分镜与表演】\n0—1.5秒 第1格\n转身\n1.5至4秒 回头\n【声音】\n0-4秒 风"
        b = "0s-1s 起步"
        plan = timeline([("A", a), ("B", b)], "24")
        self.assertEqual([m["start"] for m in plan["markers"]], [0, 36, 96])
        self.assertEqual(plan["markers"][0]["title"], "第1格 转身")
        self.assertEqual(plan["markers"][1]["title"], "回头")
        self.assertEqual(plan["frames"], 120)

    def test_fractional_frame_rate_without_per_clip_drift(self):
        plan = timeline([("A", "0—0.1秒 起步")] * 100, "24000/1001")
        self.assertEqual(plan["frames"], 240)
        for a, b in zip(plan["markers"], plan["markers"][1:]):
            self.assertEqual(a["end"], b["start"])

    def test_fail_closed(self):
        for bad in ["", "0-1s", "1-3s 飞", "0—0.001秒 飞", "0-2s 走\n1-3s 跑",
                    "0—1秒 飞\n1—?秒 落", "0-1s 看\n2-3s 笑", "【时间轴】0-2秒"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                timeline([("测试", bad)], 30)

    @unittest.skipUnless(shutil.which("ffprobe"), "needs ffprobe")
    def test_chapter_round_trip(self):
        plan = timeline([("A", "0-2秒 转身=停;#1\n2-3秒 前进")], "25")
        result = subprocess.run(["ffprobe", "-v", "error", "-of", "json", "-show_chapters",
                                 "-f", "ffmetadata", "-i", "pipe:0"], input=ffmetadata(plan) + "\n",
                                encoding="utf-8", capture_output=True, check=True, timeout=10)
        first, last = json.loads(result.stdout)["chapters"]
        self.assertEqual(first["tags"]["title"], "1.1 转身=停;#1")
        self.assertEqual(float(last["start_time"]), 2)
