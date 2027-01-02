"""生成离线逐镜审片页。选取与扫描一致的本地视频，点击时间即可定位。"""
import argparse
from collections import Counter
from fractions import Fraction
from html import escape
from pathlib import Path
import subprocess
import sys

if __package__:
    from . import continuity, cutcheck, shotmarkers
else:
    import continuity
    import cutcheck
    import shotmarkers

KINDS = {"black": "黑场", "freeze": "停帧", "silence": "静音"}


def overlaps(cue, start, end):
    # Half-open ranges: a cut exactly at the start belongs only to the next shot.
    return (cue["start"] < end and (cue["end"] is None or cue["end"] > start))


def align_video_cue(cue, rate, time_base=None):
    """Match the timestamp after container tick rounding and FFmpeg log formatting."""
    if cue["kind"] not in ("black", "freeze"):
        return cue

    def align(seconds):
        if seconds is None:
            return None
        frame_time = round(seconds * rate) / rate
        stored = frame_time
        if time_base and time_base < 1 / rate:
            # WebM and Matroska often store timestamps in whole milliseconds.
            ticks = int(frame_time / time_base + Fraction(1, 2))
            stored = ticks * time_base
        logged = float(format(float(stored), ".6g"))
        return float(frame_time) if logged == seconds else seconds

    return dict(cue, start=align(cue["start"]), end=align(cue["end"]))


def jump(seconds, label, rate=None):
    # A browser seeking to the nominal cut can still show the preceding frame.
    if rate and seconds and seconds == float(round(seconds * rate) / rate):
        seconds += 0.5 / float(rate)
    return f'<button disabled data-t="{seconds:.6f}">{escape(label)}</button>'


def prop_changes(plan, paths):
    """Match ledgers by clip position, including repeated file names and shot numbers."""
    counts = Counter(m["clip"] for m in plan["markers"])
    if len(paths) != len(counts):
        raise ValueError("请按分镜顺序为每段提供一份 --ledger CSV")
    state, changes = {}, []
    for clip, path in enumerate(paths, 1):
        try:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                changes.extend(continuity.inspect_segment(stream, clip, state, shot_count=counts[clip]))
        except ValueError as error:
            raise ValueError(f"{path}：{error}") from error
    return changes


def prop_links(plan, changes, rate):
    markers = {(m["clip"], m["shot"]): m for m in plan["markers"]}
    links = {}
    for change in changes:
        before = change["previous_source"], change["previous_shot"]
        after = change["source"], change["shot"]
        # Seek inside each frame so rounding cannot land on the other side of a cut.
        left = float((markers[before]["end"] - Fraction(1, 2)) / rate)
        right = float((markers[after]["start"] + Fraction(1, 2)) / rate)
        label = (f"{change['actor']} {change['prop']} {change['field']} "
                 f"{change['previous']}→{change['current']}")
        links.setdefault(after, []).append(
            f'<div><strong>{escape(label)}</strong><br>'
            + jump(left, f"{before[0]}.{before[1]} 尾帧")
            + jump(right, f"{after[0]}.{after[1]} 首帧") + '</div>'
        )
    return links


def render(name, plan, report, changes=None):
    rate = Fraction(plan["fps"])
    rows = []
    time_base = cutcheck.positive(report.get("time_base"))
    cues = [align_video_cue(cue, rate, time_base) for cue in report["review"]]

    def cue_link(cue, start, after=False):
        at = max(start, cue["start"])
        label = KINDS[cue["kind"]] + (" · 分镜之后" if after else f" {at:.2f}s")
        return jump(at, label, None if cue["kind"] == "silence" else rate)

    props = prop_links(plan, changes, rate) if changes else {}
    summary = ""
    if changes is not None:
        hint = "请对照上次记录的尾帧与本镜首帧。" if changes else ""
        summary = f"<p>道具记录有 {len(changes)} 项变化。{hint}</p>"
    for mark in plan["markers"]:
        start, end = float(mark["start"] / rate), float(mark["end"] / rate)
        labels = [cue_link(c, start) for c in cues if overlaps(c, start, end)]
        labels.extend(props.get((mark["clip"], mark["shot"]), []))
        review_cell = " ".join(labels) or '<span class="empty">—</span>'
        rows.append(f'<tr><td>{mark["clip"]}.{mark["shot"]} · {escape(mark["source"])}</td>'
                    f'<td>{jump(start, f"{start:.2f}s", rate)}</td>'
                    f'<td>{escape(mark["title"])}</td><td>{review_cell}</td></tr>')
    end = float(plan["frames"] / rate)
    extras = [cue_link(c, end, after=True)
              for c in cues if c["start"] >= end or (c["end"] is not None and c["end"] > end)]
    errors = " · ".join(map(escape, report["errors"])) or "规格检查通过"
    duration = report["duration"]
    length = f"{duration:.3f}s" if duration is not None else "未知"
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; media-src blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>镜译 · 逐镜审片</title>
<style>
body{{font:16px/1.65 system-ui;margin:3vw auto;max-width:1060px;padding:0 16px;color:#203c39;background:#faf8f1}}
h1{{font: bold 2rem serif}} strong{{color:#983e20}} video{{width:100%;max-height:44vh;background:#122621;position:sticky;top:0;z-index:1}}
table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;border-bottom:1px solid #c3ccc4;padding:9px 5px;overflow-wrap:anywhere}}
button{{font-size:.94rem;cursor:pointer;background:#20574e;color:white;padding:7px;border:0;border-radius:5px;margin:2px}}
button:disabled{{background:#dce6df;color:#284840;cursor:default}}td:last-child button{{border-left:4px solid #c87538}}
tr:focus-within{{background:#f8e8d1}}button{{white-space:nowrap;scroll-margin-top:45vh}}
td div{{margin:6px 0}}
@media screen and (max-width:640px){{
  table,tbody{{display:block}}thead{{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}}
  tr{{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;border-bottom:1px solid #c3ccc4;padding:8px 0}}
  td{{border:0;padding:1px 5px}}td:nth-child(n+3){{grid-column:1/-1}}td:first-child{{font-weight:bold}}
  .empty{{display:none}}button{{min-height:42px;padding:8px 12px}}
}}
@media print{{video,input,label{{display:none}}}}
</style>
<main><h1>镜译 · 逐镜审片</h1>
<p>{escape(name)}　计划 {end:.3f}s　实测 {length}　画幅 {escape(report["aspect"])}　{escape(plan["fps"])} fps</p>
<p><strong>{errors}</strong>　音画扫描有 {len(cues)} 处待复核。停帧、黑场或静音可能是刻意安排。</p>
{summary}
<label>选择同一成片以启用定位 <input type="file" accept="video/*"></label>
<p id="status" role="status">仅在本机读取。分镜内容已写入此页。</p>
<video controls playsinline></video>
<p>{" ".join(extras)}</p>
<table><thead><tr><th>段.镜</th><th>起点</th><th>原分镜</th><th>复核位置</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></main>
<script>
const pick=document.querySelector('input'), player=document.querySelector('video'),
      statusLine=document.getElementById('status'), jumps=document.querySelectorAll('button[data-t]');
let url;
function enable(ok){{for(const b of jumps)b.disabled=!ok || Number(b.dataset.t)>=player.duration;}}
pick.onchange=()=>{{
  const file=pick.files[0];if(!file)return;
  enable(false);if(url)URL.revokeObjectURL(url);
  url=URL.createObjectURL(file);player.src=url;
  statusLine.textContent='正在打开 '+file.name;
}};
player.onloadedmetadata=()=>{{enable(true);statusLine.textContent='点击时间或复核位置跳转 · '+pick.files[0].name;}};
player.onerror=()=>{{enable(false);statusLine.textContent='浏览器无法播放该文件，请在剪辑软件中按秒定位。';}};
for(const b of jumps)b.onclick=()=>{{player.pause();player.currentTime=Number(b.dataset.t);}};
</script></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("scripts", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, action="append", help="每段一份道具 CSV，按分镜顺序重复传入")
    parser.add_argument("--aspect", help="例如 16:9")
    parser.add_argument("--audio", choices=["any", "none", "required"], default="any")
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise ValueError(f"请使用新文件名，已存在 {args.output}")
        info = cutcheck.probe(args.file)
        fps = cutcheck.inspect(info)["fps"]
        if not fps:
            raise ValueError("无法获取帧率")
        clips = [(p.name, p.read_text(encoding="utf-8-sig")) for p in args.scripts]
        plan = shotmarkers.timeline(clips, fps)
        changes = prop_changes(plan, args.ledger) if args.ledger else None
        report = cutcheck.inspect(info, seconds=plan["frames"] / Fraction(fps),
                                  aspect=args.aspect, audio=args.audio)
        report["review"] = cutcheck.scan(args.file, info, report)
        page = render(args.file.name, plan, report, changes)
        with args.output.open("x", encoding="utf-8") as out:
            out.write(page)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))
    print(args.output)
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
