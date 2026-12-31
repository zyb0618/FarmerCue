"""Check final Chinese ShotSpeak prompts locally. Python 3.9+, standard library only."""
import argparse
import re
import sys
from decimal import Decimal
from pathlib import Path

CUE = "第一帧参考首帧锁定人物和分镜，第二帧硬切到"
MUSIC = re.compile(
    r"B[ ._-]*G[ ._-]*M|配乐|背景乐|音乐|伴奏|乐曲|旋律|乐声|钢琴|弦乐|管弦|木管|八音盒|"
    r"电子乐|电子音渐|低频电子音|配器|配曲|节拍器伴随|乐队奏|乐器伴随|鼓点|原声带|soundtrack|background\s+music|music\s+score", re.I)
NEGATIVE = re.compile(
    r"禁止|不要|避免|不得|严禁|杜绝|负面提示|负面词|不允许|"
    r"(?:无|不|没有|去掉|不加|无需|禁止加入|排除)(?:任何)?(?:字幕|水印|旁白|配乐|背景音乐|音乐|背景乐|BGM|显示|增指|穿透|穿模|戴眼镜|眼镜|切镜)", re.I)
HEADER = re.compile(r"(?m)^[ \t]*【([^】\n]+)】")
STAMP = re.compile(r"(?m)^[ \t]*(\d+(?:\.\d+)?)\s*(?:秒|s)?\s*[-–—~～至]\s*(\d+(?:\.\d+)?)\s*(?:秒|s)")
GRID = re.compile(r"第\s*(\d+)\s*格")
QUOTE = re.compile(r"『([^』\n]+)』|「([^」\n]+)」|“([^”\n]+)”")
SPEECH = re.compile(r"(?:说|喊|问|答|台词|对白|男声|女声|旁白|独白|口令|低语|念|(?<![街通轨隧车跑河味知过])道(?=\s*[：:，,]?\s*$)|叫|耳语|开口)[^。！？\n]{0,24}$")


def voice_copy(text):
    # Keep quoted production commands visible. Only mask lines attributed to a speaker.
    def mask(match):
        before = text[max(0, match.start() - 40):match.start()]
        if SPEECH.search(before):
            return " " * len(match[0])
        return match[0]
    return QUOTE.sub(mask, text)


def section_parts(text):
    marks = list(HEADER.finditer(text))
    for i, m in enumerate(marks):
        stop = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        yield m[1], text[m.end():stop].strip()


def inspect(text, seconds=None, grids=None, *, short=False, silent=False,
            allow_music=False, allow_narration=False, limit=None, strict_length=False, landscape=False):
    errors = []
    notes = []
    count = len(text)
    if not text.strip():
        errors.append("正文为空")
    if limit is not None and count > limit:
        errors.append(f"超过指定上限 {limit}")
    if not short and (limit is None or limit >= 1850) and not 1850 <= count <= 1900:
        (errors if strict_length else notes).append("偏离完整叙事参考篇幅 1850–1900，按信息量复核")
    body = voice_copy(text)
    if silent and (body != text or re.search(
            r"【(?:声音|音频|音效|声场|声轨)|听见|听到|响起|雨声|脚步声|响声|声响|旁白|独白", text)):
        errors.append("静音模式仍有发声指令")
    if not allow_narration:
        for match in re.finditer("旁白|解说词|解说声", NEGATIVE.sub(lambda m: " " * len(m[0]), body)):
            errors.append(f"第{body.count(chr(10), 0, match.start())+1}行 旁白线索「{match[0]}」")
    for label, pattern in (("配乐或乐器线索", MUSIC), ("排除式表达", NEGATIVE),
                           ("依赖其他段", re.compile("同上|如上段|参照上一段|沿用上段|接上段|同前一段"))):
        if pattern is MUSIC and allow_music:
            continue
        seen = set()
        scan = body
        if pattern is MUSIC:
            scan = NEGATIVE.sub(lambda m: " " * len(m[0]), scan)
            scan = re.sub(r"战鼓的鼓点", "战鼓的  ", scan)
            # Narrow exception for a visible, localized sound source.
            scan = re.sub(r"画内声源[：:][^。；\n]{0,32}?(钢琴|八音盒|木管|弦乐|鼓点)",
                          lambda m: m[0][:-len(m[1])] + " " * len(m[1]), scan)
        for m in pattern.finditer(scan):
            if m[0] not in seen:
                errors.append(f"第{body.count(chr(10), 0, m.start())+1}行 {label}「{m[0]}」")
                seen.add(m[0])
    if short and grids is None and seconds is None:
        return errors, notes
    sections = list(section_parts(text))

    def get(pattern):
        return "\n".join(v for h, v in sections if re.search(pattern, h)).strip()

    shots = get("分镜|时间轴|镜头调度")
    if not short:
        if not re.split(r"(?m)^[ \t]*【", text, maxsplit=1)[0].strip():
            errors.append("补开场概述")
        art = get("美术|画风|笔触|视觉风格|绘制")
        people = get("人物|角色|造型")
        space = get("空间|环境|场景|人物|角色")
        sound = get("声音|音频|音效|声场|声轨")
        if not re.search("线|笔|质感|纹理|材质|色|光|画法|影调", art):
            errors.append("补美术设定和具体画法或光色")
        if not landscape and not re.search("岁|发|眉|眼|脸|身|衣|穿|袖|服|肩|形态|轮廓|毛|外形", people):
            errors.append("补人物造型与识别特征")
        if not re.search("左|右|前|后|旁|侧|处|内|外|背景|远|近|上方|下方|中央|中间|边|位置", space):
            errors.append("补空间方位，可并入人物与空间")
        if not silent and not re.search("声|响|听|音|雨|风|对白|呼吸|脚步|摩擦|敲|碰|擦|说|鸣", sound):
            errors.append("补声音段，写清现场声源")
        if not shots:
            errors.append("缺分镜与表演正文")
        if any(not value or re.fullmatch(r"待填|待定|略|[.…]+", value) for _, value in sections):
            errors.append("存在空栏目或占位符")
    timeline = shots or text
    times = list(STAMP.finditer(timeline))
    last = Decimal(0)
    order = []
    if not times:
        errors.append("分镜缺少起止秒数")
    for i, stamp in enumerate(times):
        start, end = map(Decimal, stamp.groups())
        action = timeline[stamp.end():times[i+1].start() if i+1 < len(times) else None]
        if start != last or end <= start:
            errors.append(f"第{i+1}拍时码断开、重叠或倒置，应从 {last} 秒开始")
        last = end
        if not re.search(r"[\u4e00-\u9fffA-Za-z]", GRID.sub("", action).replace("续", "")):
            errors.append(f"第{i+1}拍缺少动作")
        if grids is not None:
            cells = [int(x) for x in GRID.findall(action)]
            if not cells:
                errors.append(f"第{i+1}拍缺格号")
            for cell in cells:
                if not order or order[-1] != cell:
                    order.append(cell)
    if seconds is not None and last != seconds:
        errors.append(f"落幅 {last} 秒，应为 {seconds} 秒")
    if grids is not None:
        opening = re.split("[。！\\n]", text[len(CUE):])[0].strip()
        if not text.startswith(CUE) or not opening or opening.startswith(("…", "...", "［", "【")):
            errors.append("补第二帧硬切与具体首镜")
        if not ("从左到右" in text and ("从上到下" in text or "逐行" in text)
                and "全屏" in text and "尾帧" in text):
            errors.append("补读格顺序、单幅全屏和尾帧落点")
        if not order or order[0] != 1 or order[-1] != grids or any(
                b != a+1 for a, b in zip(order, order[1:])):
            errors.append(f"格号应按 1 到 {grids} 连续读取，实读 {order}")
    return errors, notes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", type=Path, nargs="+")
    p.add_argument("--seconds", type=Decimal, help="expected duration per file")
    p.add_argument("--grids", type=int, help="expected action cells per storyboard")
    p.add_argument("--short", action="store_true", help="custom short format, skip full sections")
    p.add_argument("--landscape", action="store_true", help="no character required")
    sound = p.add_mutually_exclusive_group()
    sound.add_argument("--silent", action="store_true", help="omit sound section requirement")
    sound.add_argument("--allow-music", action="store_true", help="explicitly requested scored generation")
    p.add_argument("--allow-narration", action="store_true", help="explicitly requested narration")
    length = p.add_mutually_exclusive_group()
    length.add_argument("--limit", type=int, help="hard character ceiling")
    length.add_argument("--strict-length", action="store_true", help="enforce 1850–1900")
    p.add_argument("--deliver", type=Path, help="create a NEW directory with checked copies only")
    args = vars(p.parse_args())
    if args["silent"] and args["allow_narration"]:
        p.error("silent conflicts with narration")
    files = args.pop("files")
    dest = args.pop("deliver")
    if args["seconds"] is not None and (not args["seconds"].is_finite() or args["seconds"] <= 0):
        p.error("seconds must be positive")
    if any(args[k] is not None and args[k] < 1 for k in ("grids", "limit")):
        p.error("grids and limit must be positive")
    if args["short"] and args["strict_length"]:
        p.error("choose full or short form")
    outputs = {}
    failed = False
    for path in files:
        # Normalize Windows line breaks to LF and discard only the file terminator.
        text = path.read_text(encoding="utf-8-sig").removesuffix("\n")
        errors, notes = inspect(text, **args)
        print(f"{path.name} | {len(text)} 字符（含换行） | {'FAIL' if errors else 'PASS'}")
        for item in errors + notes:
            print("  -", item)
        failed |= bool(errors)
        if path.name.casefold() in outputs:
            p.error("duplicate output name")
        outputs[path.name.casefold()] = (path.name, text)
    if failed:
        return 1
    if dest:
        dest.mkdir()
        for name, text in outputs.values():
            with (dest / name).open("xb") as out:
                out.write(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError) as exc:
        sys.exit(f"ShotSpeak: {exc}")
