"""本地成片规格核验。例：python tools/cutcheck.py final.mp4 --seconds 45 --aspect 16:9 --audio required"""
import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def positive(raw):
    """Accept an integer, decimal or exact fraction, never NaN or infinity."""
    try:
        value = Fraction(str(raw).replace(":", "/"))
    except (ValueError, ZeroDivisionError):
        return None
    return value if value > 0 else None


def probe(path):
    if not path.is_file():
        raise ValueError(f"找不到本地文件 {path}")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-of", "json",
         "-show_streams", "-show_format", str(path.resolve())],
        capture_output=True, encoding="utf-8", errors="replace", timeout=60,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "ffprobe 无法读取文件")
    return json.loads(result.stdout)


def video_stream(info):
    videos = [s for s in info.get("streams", []) if s.get("codec_type") == "video"
              and not s.get("disposition", {}).get("attached_pic")]
    if not videos:
        raise ValueError("没有可播放的视频轨")
    return next((s for s in videos if s.get("disposition", {}).get("default")), videos[0])


def stream_duration(stream):
    # ffprobe's rounded seconds can push an exact one-frame difference over the limit.
    ticks = positive(stream.get("duration_ts"))
    base = positive(stream.get("time_base"))
    if ticks and base:
        return ticks * base
    return positive(stream.get("duration"))


def inspect(info, *, seconds=None, aspect=None, audio="any"):
    video = video_stream(info)
    width, height = video.get("width"), video.get("height")
    if not width or not height:
        raise ValueError("缺少视频尺寸")
    # A file's display aspect can differ from its stored pixel dimensions.
    sar = positive(video.get("sample_aspect_ratio")) or Fraction(1)
    display = Fraction(width, height) * sar
    rotation = next((item["rotation"] for item in video.get("side_data_list", [])
                     if "rotation" in item), video.get("tags", {}).get("rotate", 0))
    angle = int(rotation) % 360
    if angle % 90:
        raise ValueError(f"无法核验非直角旋转 {angle}° 的显示比例")
    if angle in (90, 270):
        display = 1 / display
    fps = positive(video.get("avg_frame_rate")) or positive(video.get("r_frame_rate"))
    duration = stream_duration(video)
    source = "video"
    if duration is None:
        duration = positive(info.get("format", {}).get("duration"))
        source = "container" if duration else "unknown"
    audio_count = sum(s.get("codec_type") == "audio" for s in info["streams"])
    errors = []
    if seconds is not None:
        target = positive(seconds)
        if not target:
            raise ValueError("预期时长应大于零")
        tolerance = 1 / fps if fps else Fraction(1, 1000)
        if not duration:
            errors.append("无法验证时长")
        elif abs(duration - target) > tolerance:
            errors.append(f"时长偏差 {float(duration - target):+.3f} 秒")
    if aspect is not None:
        if not positive(aspect):
            raise ValueError("画幅应为正比例，例如 16:9")
        if display != positive(aspect):
            errors.append(f"显示画幅 {display} 与预期 {aspect} 不符")
    if audio == "required" and not audio_count:
        errors.append("缺少音轨")
    if audio == "none" and audio_count:
        errors.append("包含音轨")
    return dict(duration=float(duration) if duration else None, duration_source=source,
                aspect=str(display), rotation=angle, fps=str(fps) if fps else None,
                time_base=video.get("time_base"), audio_tracks=audio_count, errors=errors)


def intervals(log, duration):
    """Extract only filter messages. Keep an unfinished freeze visible at EOF."""
    number = r"(-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)"
    events, opened = [], {}

    def add(kind, start, stop):
        if stop is not None and stop < start:
            return
        events.append({"kind": kind, "start": max(0.0, start), "end": stop})

    for line in log.splitlines():
        if not line.startswith(("[blackdetect @", "[freezedetect @", "[silencedetect @")):
            continue
        pair = re.search(r"black_start:\s*" + number + r"\s+black_end:\s*" + number, line)
        if pair:
            add("black", float(pair[1]), float(pair[2]))
            continue
        mark = re.search(r"(silence|freeze)_(start|end):\s*" + number, line)
        if mark:
            kind, edge, timestamp = mark.groups()
            if edge == "start":
                opened[kind] = float(timestamp)
            elif kind in opened:
                add(kind, opened.pop(kind), float(timestamp))
    for kind, start in opened.items():
        add(kind, start, duration)
    return sorted(events, key=lambda item: (item["start"], item["kind"]))


def pad_timing(video, container):
    """Correct a one-tick early tpad frame on a millisecond Matroska track."""
    if ("matroska" not in container.get("format_name", "").split(",")
            or container.get("start_time") != "0.000000" or video.get("start_pts") != 0
            or video.get("time_base") != "1/1000"):
        return ""
    # Use only the selected track. Audio may outlast the picture.
    tag = video.get("tags", {}).get("DURATION", "")
    match = re.fullmatch(r"(\d{2,6}):([0-5]\d):([0-5]\d)\.(\d{3})0*", tag)
    rate = positive(video.get("avg_frame_rate"))
    if not match or not rate or rate != positive(video.get("r_frame_rate")):
        return ""
    hours, minutes, seconds, millis = map(int, match.groups())
    end = ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis
    frames = round(end * rate / 1000)
    if not frames or abs(frames * 1000 / rate - end) > Fraction(1, 2):
        return ""
    # N starts at zero. Match both the expected padding index and timestamp
    # before switching to microseconds. Leave other frame times untouched.
    return f"setpts='PTS+eq(N,{frames})*eq(PTS,{end - 1})',"


def scan(path, info, report):
    """Analyze the selected picture track and the first audio track in one pass."""
    video = video_stream(info)
    # At EOF blackdetect otherwise stops at the last frame's start. Feed it
    # one white frame after freeze detection to close the interval at the cut.
    # Give blackdetect microsecond ticks so 0.10 s cannot truncate to two
    # frames on a coarse time base such as 1/24 or 1/25.
    command = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-v", "info",
               "-xerror", "-protocol_whitelist", "file", "-i", str(path.resolve()),
               "-map", f"0:{video['index']}", "-vf",
               "freezedetect=n=-50dB:d=0.50,tpad=stop=1:color=white,"
               f"{pad_timing(video, info.get('format', {}))}settb=AVTB,blackdetect=d=0.10"]
    if report["audio_tracks"]:
        audio = next(s for s in info["streams"] if s.get("codec_type") == "audio")
        filters = ["silencedetect=n=-50dB:d=0.5"]
        # A decoded AAC packet can extend past the track's last playable sample.
        # Trim to the audio's own length so real audio after the video is kept.
        length = stream_duration(audio)
        if audio.get("codec_name") == "aac" and length:
            filters.insert(0, f"atrim=duration={float(length):.9f}")
        command.extend(["-map", "0:a:0", "-af", ",".join(filters)])
    result = subprocess.run(command + ["-f", "null", "-"], stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE, encoding="utf-8", errors="replace", timeout=300)
    if result.returncode:
        raise ValueError("无法解码成片：" + result.stderr[-600:])
    return intervals(result.stderr, report["duration"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--seconds")
    parser.add_argument("--aspect")
    parser.add_argument("--audio", choices=["none", "required", "any"], default="any")
    parser.add_argument("--scan", action="store_true", help="用 FFmpeg 标出黑场、停帧与静音供复核")
    args = parser.parse_args()
    try:
        info = probe(args.file)
        report = inspect(info, seconds=args.seconds, aspect=args.aspect, audio=args.audio)
        if args.scan:
            report["review"] = scan(args.file, info, report)
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
