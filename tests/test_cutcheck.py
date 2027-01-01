import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import cutcheck as cut


def sample(**extra):
    video = dict(codec_type="video", width=720, height=576, sample_aspect_ratio="64:45",
                 avg_frame_rate="30000/1001", duration="45")
    video.update(extra)
    return {"streams": [{"codec_type": "video", "disposition": {"attached_pic": 1}}, video]}


class Specifications(unittest.TestCase):
    def test_rotation_and_anamorphic_pixels(self):
        info = sample(side_data_list=[{"rotation": -90}])
        self.assertEqual(cut.inspect(info, aspect="9:16")["errors"], [])
        self.assertTrue(cut.inspect(info, aspect="16:9")["errors"])

    def test_exact_one_frame_tolerance(self):
        self.assertFalse(cut.inspect(sample(duration="45.033"), seconds=45)["errors"])
        self.assertTrue(cut.inspect(sample(duration="45.034"), seconds=45)["errors"])

    def test_duration_provenance(self):
        info = sample(duration="N/A")
        self.assertTrue(cut.inspect(info, seconds=45)["errors"])
        info["format"] = {"duration": "45"}
        self.assertEqual(cut.inspect(info, seconds=45)["duration_source"], "container")

    def test_no_video_invalid_request_and_audio_policy(self):
        with self.assertRaises(ValueError):
            cut.inspect({"streams": sample()["streams"][:1]})
        for value in ("0", "-1", "NaN", "1:0"):
            with self.assertRaises(ValueError):
                cut.inspect(sample(), aspect=value)
        self.assertTrue(cut.inspect(sample(), audio="required")["errors"])
        info = sample()
        info["streams"].append({"codec_type": "audio"})
        self.assertTrue(cut.inspect(info, audio="none")["errors"])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class LocalFile(unittest.TestCase):
    def test_read_only_inspection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "成片 1.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "testsrc2=size=160x90:rate=24:duration=1", "-c:v", "mpeg4", str(path)],
                           check=True, timeout=20)
            before = path.read_bytes()
            result = subprocess.run([sys.executable, cut.__file__, str(path), "--seconds", "1",
                                     "--aspect", "16:9", "--audio", "none"],
                                    capture_output=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["fps"], "24")
            self.assertEqual(path.read_bytes(), before)
