"""把多段分镜的相对时间轴接成一条剪辑时间线。支持 JSON 和 FFmetadata 章节。"""
import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path


STAMP = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(?:秒|s)?\s*[-–—~～至]\s*(\d+(?:\.\d+)?)\s*(?:秒|s)\s*(.*)$")
HEADER = re.compile(r"^\s*【([^】]+)】(.*)$")


def segment(text, label):
    """Use only the storyboard section if present, keeping multiline action notes."""
    sectioned = any(HEADER.match(line) for line in text.splitlines())
    active = not sectioned
    shots, last = [], Fraction(0)
    for line_no, line in enumerate(text.splitlines(), 1):
        header = HEADER.match(line)
        if header:
            active = any(k in header[1] for k in ("分镜", "时间轴", "镜头调度"))
            line = header[2]
        if not active or not line.strip():
            continue
        match = STAMP.match(line)
        if not match:
            if not shots or re.match(r"^\s*\d+(?:\.\d+)?\s*(?:秒|s)?\s*[-–—~～至]", line):
                raise ValueError(f"{label} 第{line_no}行时码不完整")
            shots[-1][2] += " " + line.strip()
            continue
        start, end = map(Fraction, match.groups()[:2])
        if start != last or end <= start:
            raise ValueError(f"{label} 第{line_no}行时码有间隙、重叠或倒置")
        shots.append([start, end, match[3].strip()])
        last = end
    if not shots or any(not shot[2].strip() for shot in shots):
        raise ValueError(f"{label} 缺分镜或动作")
    return shots


def timeline(clips, fps):
    rate = Fraction(fps)
    if rate <= 0 or not clips:
        raise ValueError("需要正帧率和分镜")
    offset = Fraction(0)
    markers = []
    for index, (label, text) in enumerate(clips, 1):
        shots = segment(text, label)
        for n, (start, end, title) in enumerate(shots, 1):
            # Round absolute boundaries once, never round and sum individual durations.
            a, b = (int((offset + v) * rate + Fraction(1, 2)) for v in (start, end))
            if b <= a:
                raise ValueError(f"{label} 第{n}镜在目标帧率下不足一帧")
            markers.append(dict(clip=index, shot=n, source=label, start=a, end=b, title=title.strip()))
        offset += shots[-1][1]
    return dict(fps=str(rate), frames=markers[-1]["end"], markers=markers)


def ffmetadata(plan):
    fps = Fraction(plan["fps"])
    output = [";FFMETADATA1"]
    for m in plan["markers"]:
        title = re.sub(r"([\\=;#])", r"\\\1", m["title"])
        output.extend(["[CHAPTER]", f"TIMEBASE={fps.denominator}/{fps.numerator}",
                       f"START={m['start']}", f"END={m['end']}",
                       f"title={m['clip']}.{m['shot']} {title}"])
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--fps", required=True, help="如 24 或 30000/1001")
    parser.add_argument("--format", choices=["json", "ffmetadata"], default="json")
    args = parser.parse_args()
    try:
        result = timeline([(p.name, p.read_text(encoding="utf-8-sig")) for p in args.files], args.fps)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.error(str(error))
    print(ffmetadata(result) if args.format == "ffmetadata" else json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())
