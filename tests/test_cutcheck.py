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

    def test_one_frame_boundary_uses_track_ticks(self):
        # MP4 at 24 fps, with ffprobe's decimal durations rounded outwards.
        for ticks, seconds in [(11776, "0.958333"), (12800, "1.041667")]:
            with self.subTest(ticks=ticks):
                info = sample(avg_frame_rate="24", time_base="1/12288",
                              duration_ts=ticks, duration=seconds)
                self.assertEqual(cut.inspect(info, seconds=1)["errors"], [])
                # A single extra tick really is outside the tolerance.
                info["streams"][1]["duration_ts"] += 1 if ticks > 12288 else -1
                self.assertTrue(cut.inspect(info, seconds=1)["errors"])

    def test_duration_provenance(self):
        for fields in (dict(duration_ts=90, time_base="0/0"),
                       dict(duration_ts="N/A", time_base="1/24")):
            self.assertEqual(cut.inspect(sample(**fields))["duration"], 45)
        info = sample(duration="N/A")
        self.assertTrue(cut.inspect(info, seconds=45)["errors"])
        info["format"] = {"duration": "45"}
        self.assertEqual(cut.inspect(info, seconds=45)["duration_source"], "container")

    def test_pad_timing_requires_consistent_track_metadata(self):
        container = dict(format_name="matroska,webm", start_time="0.000000", duration="1.0")
        video = dict(time_base="1/1000", start_pts=0, avg_frame_rate="60", r_frame_rate="60",
                     tags={"DURATION": "00:00:01.000000000"})
        for fields in [dict(tags={}), dict(tags={"DURATION": "00:00:00.993000000"}),
                       dict(tags={"DURATION": "bad"}), dict(start_pts=3),
                       dict(avg_frame_rate="30"), dict(time_base="1/60")]:
            with self.subTest(fields=fields):
                self.assertEqual(cut.pad_timing({**video, **fields}, container), "")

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

    def test_black_tail_includes_the_last_frame_only_when_black(self):
        # At 24 fps, three black frames meet the 0.10 s threshold, two do not.
        for first, last, detected in [(21, 23, True), (22, 23, False), (20, 22, True)]:
            with self.subTest(first=first, last=last), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "tail.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                "testsrc2=size=160x90:rate=24:d=1,"
                                f"drawbox=color=black:t=fill:enable='between(n,{first},{last})'",
                                "-c:v", "mpeg4", str(path)], check=True, timeout=20)
                info = cut.probe(path)
                cues = cut.scan(path, info, cut.inspect(info))
                black = [(c["start"], c["end"]) for c in cues if c["kind"] == "black"]
                self.assertEqual(len(black), int(detected))
                if detected:
                    self.assertAlmostEqual(black[0][0], first / 24, places=5)
                    self.assertAlmostEqual(black[0][1], (last + 1) / 24, places=5)

    def test_black_tail_at_millisecond_track_boundary(self):
        # These MKV tracks have a 16 ms final packet. The video ends a tick
        # after that packet, and the audio continues past the picture.
        for rate, end in [("60", 1.0), ("60000/1001", 1.001)]:
            for count in (5, 6):
                with self.subTest(rate=rate, count=count), tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "tail.mkv"
                    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                    f"testsrc2=size=96x54:rate={rate},trim=end_frame=60,"
                                    f"drawbox=color=black:t=fill:enable='gte(n,{60 - count})'",
                                    "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono:d=1.5",
                                    "-c:v", "ffv1", "-c:a", "pcm_s16le", str(path)],
                                   check=True, timeout=20)
                    info = cut.probe(path)
                    cues = cut.scan(path, info, cut.inspect(info))
                    black = [c for c in cues if c["kind"] == "black"]
                    self.assertEqual(len(black), int(count == 6))
                    if black:
                        self.assertAlmostEqual(black[0]["start"], end - 0.1)
                        self.assertAlmostEqual(black[0]["end"], end)

    def test_black_threshold_with_one_tick_per_frame(self):
        # The three-frame interval is exactly 0.10 s at 30 fps. The two-frame
        # tail is always shorter, even when 0.10 s falls between Y4M ticks.
        for fps in (24, 25, 30):
            with self.subTest(fps=fps), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "coarse.y4m"
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                f"testsrc2=size=96x54:rate={fps}:d=1,"
                                f"drawbox=color=black:t=fill:enable='between(n,3,5)+gte(n,{fps - 2})'",
                                str(path)], check=True, timeout=20)
                info = cut.probe(path)
                cues = cut.scan(path, info, cut.inspect(info))
                black = [(c["start"], c["end"]) for c in cues if c["kind"] == "black"]
                self.assertEqual(len(black), 1, black)
                self.assertAlmostEqual(black[0][0], 3 / fps, places=5)
                self.assertAlmostEqual(black[0][1], 6 / fps, places=5)

    def test_real_freeze_silence_and_black_are_review_cues(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "黑场.mkv"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=black:size=160x90:rate=10:duration=1", "-f", "lavfi",
                            "-i", "anullsrc=channel_layout=mono:sample_rate=8000:d=1",
                            "-c:v", "ffv1", "-c:a", "pcm_s16le", str(path)], check=True, timeout=20)
            run = subprocess.run([sys.executable, cut.__file__, str(path), "--scan"],
                                 capture_output=True, timeout=20)
            self.assertEqual(run.returncode, 0, run.stderr)
            cues = json.loads(run.stdout)["review"]
            self.assertEqual({c["kind"] for c in cues}, {"black", "freeze", "silence"})
            for c in cues:
                self.assertEqual(c["start"], 0)
                self.assertGreaterEqual(c["end"], 0.89)


class FilterMessages(unittest.TestCase):
    def test_overlapping_events_and_open_ends(self):
        log = """title: silence_start: 99
[freezedetect @ 0x0] lavfi.freezedetect.freeze_start: 1.25
[silencedetect @ 0x1] silence_start: 1.5
[blackdetect @ 0x2] black_start:2 black_end:2.5 black_duration:0.5
[freezedetect @ 0x0] lavfi.freezedetect.freeze_end: 3
"""
        reports = cut.intervals(log, None)
        self.assertEqual([r["end"] for r in reports], [3, None, 2.5])
        self.assertEqual(cut.intervals(log, 4)[1]["end"], 4)
