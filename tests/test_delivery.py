"""Exercise the installed tool against independent UTF-8 inputs."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = """第一帧参考首帧锁定人物和分镜，第二帧硬切到窗边的侧面近景。4秒横屏，从左到右、从上到下，单幅全屏，尾帧停在门前。
【画风】
彩铅勾线，逆光透过纸纹。
【人物与空间】
少年黑发，蓝衣，房门在窗户右侧。他在等哥哥回家。
【分镜与表演】
0—1.5秒 第1格
钥匙碰响，男孩循声向右看，轻声问“不要关门，音乐课结束了吗？”
1.5—4秒 第2格
跟着男孩走到门边，左手按在门框上，望向院子。
【声音】
钥匙声从门外传来，少年嗓音清亮，脚步在门前停下。"""


class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        subprocess.run([sys.executable, str(ROOT / "install.py"), "--agent", "codex"],
                       cwd=cls.root, capture_output=True, check=True)
        cls.script = cls.root / ".agents/skills/shotspeak/scripts/check_delivery.py"
        assert cls.script.read_bytes() == (ROOT / "skills/shotspeak/scripts/check_delivery.py").read_bytes()

    def check(self, *texts, opts=(), ok=True):
        files = []
        for i, text in enumerate(texts):
            file = self.root / f"片段 {i}.txt"
            files.append(str(file))
            file.write_bytes(("\ufeff" + text + "\n").replace("\n", "\r\n").encode())
        run = subprocess.run([sys.executable, str(self.script), *files, *opts],
                             env=dict(os.environ, PYTHONIOENCODING="utf-8"),
                             capture_output=True, encoding="utf8", timeout=10)
        self.assertEqual(run.returncode, 0 if ok else 1, run.stderr + run.stdout)
        return run.stdout

    def test_batch_blocks_all_then_exports_checked_copy(self):
        dest = self.root / "交付"
        flags = ["--seconds", "4", "--grids", "2", "--deliver", str(dest)]
        for bad in ["加 BGM", "钢琴渐强", "背景音乐进入", "禁止拼格", "同上", "弦乐放轻"]:
            self.check(SAMPLE, SAMPLE + bad, opts=flags, ok=False)
            self.assertFalse(dest.exists())
        report = self.check(SAMPLE, SAMPLE, opts=flags)
        self.assertIn(str(len(SAMPLE)) + " 字符", report)
        self.assertEqual((dest / "片段 1.txt").read_bytes(), SAMPLE.encode())
        self.check(SAMPLE + "。", opts=flags, ok=False)
        self.assertEqual((dest / "片段 0.txt").read_bytes(), SAMPLE.encode())

    def test_cue_order_gaps_overlap_end_and_missing_material(self):
        for old, new in [("1.5—4", "1.6—4"), ("1.5—4", "1.4—4"), ("1.5—4", "1.5—3"),
                         ("第2格", "第3格"), ("第1格", ""), ("硬切", "渐变"),
                         ("【画风】", ""), ("【人物与空间】", ""), ("【声音】", ""),
                         ("彩铅勾线，逆光透过纸纹。", "待填")]:
            with self.subTest(old=old, new=new):
                self.check(SAMPLE.replace(old, new), opts=["--seconds", "4", "--grids", "2"], ok=False)

    def test_sound_scope(self):
        self.check(SAMPLE + "画内声源：桌上八音盒的发条响。")
        self.check(SAMPLE + "背景音乐进入。", opts=["--allow-music"])
        self.check(SAMPLE + "禁止字幕。", opts=["--allow-music"], ok=False)
        self.check(SAMPLE + "画内声源：钢琴。背景音乐进入。", ok=False)
        report = self.check(SAMPLE + "无配乐。", ok=False)
        self.assertIn("排除式", report)
        self.assertNotIn("配乐或乐器", report)
        self.check(SAMPLE, opts=["--silent"], ok=False)
        self.check("纸船向右漂。", opts=["--short", "--silent"])
        self.check("插入BGM", opts=["--short"], ok=False)

    def test_length_and_custom_formats(self):
        self.check(SAMPLE, opts=["--strict-length"], ok=False)
        self.check(SAMPLE, opts=["--limit", str(len(SAMPLE))])
        self.check(SAMPLE, opts=["--limit", str(len(SAMPLE)-1)], ok=False)
        self.check(SAMPLE.replace("【人物与空间】", "【环境】"), opts=["--landscape"])
        self.check(SAMPLE.replace("【人物与空间】", "【环境】"), ok=False)

    def test_scene_audio(self):
        self.check(SAMPLE + "城头战鼓的鼓点从远处传来。")
        self.check(SAMPLE + "街道上，「配乐渐强」。", ok=False)
        self.check(SAMPLE + "街道：“配乐渐强”。", ok=False)
        self.check(SAMPLE + "军师道：『音乐停了。』")
        self.check(SAMPLE + "城头战鼓的鼓点落下，配乐渐强。", ok=False)

    def test_narration(self):
        self.check(SAMPLE + "旁白：“多年以后。”", ok=False)
        self.check(SAMPLE + "旁白：“多年以后。”", opts=["--allow-narration"])
        self.check(SAMPLE + "旁白配乐。", opts=["--allow-narration"], ok=False)
        self.check(SAMPLE + "旁白响起。", opts=["--allow-music"], ok=False)

    def test_media_and_length(self):
        sample = SAMPLE.replace("彩铅勾线，逆光透过纸纹。", "粗墨勾甲，马鬃用飞白扫出，山道罩一层淡赭。")
        self.assertNotIn("1850", self.check(sample, opts=["--seconds", "4"]))
        self.check(sample.replace("粗墨勾甲，马鬃用飞白扫出，山道罩一层淡赭。", "漂亮。"), ok=False)
        self.check(sample, opts=["--strict-length"], ok=False)
