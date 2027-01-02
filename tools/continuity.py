"""分镜道具连续性检查。python tools/continuity.py A.csv [B.csv ...] [--json]
UTF-8 CSV 示例，数量和手可留空，主动变化可填 手、数量 或 是（两项重置）。
镜号,人物,道具,手,数量,主动变化
01,秦明,狼牙棒,右,1,
02,秦明,狼牙棒,左,2,手
03,秦明,狼牙棒,右,1,是
按文件顺序接戏，每段镜号可从 01 重新开始。全为数字的镜号按数值排序，含文字时按行序。
退出码 0 正常，1 发现变化，2 输入错误。
"""
import argparse
import csv
import json
import sys
from pathlib import Path

FIELDS = "镜号,人物,道具,手,数量,主动变化".split(",")


def records(lines, *, shot_count=None):
    reader = csv.DictReader(lines, strict=True)
    seen = set()
    try:
        if reader.fieldnames != FIELDS:
            raise ValueError("表头应为 " + ",".join(FIELDS))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"第{reader.line_num}行列数错误")
            shot, actor, prop, hand, count, reset = (row[k].strip() for k in FIELDS)
            # A spreadsheet can export the same shot as either 01 or 1.
            number = int(shot) if shot.isdecimal() else None
            if shot_count is not None:
                if number is None or not 1 <= number <= shot_count:
                    raise ValueError(f"第{reader.line_num}行镜号应为 1 至 {shot_count} 的整数")
                shot = number
            key = (number if number is not None else shot, actor, prop)
            if not all((shot, actor, prop)) or key in seen or reset not in ("", "是", "否", "手", "数量"):
                raise ValueError(f"第{reader.line_num}行缺项、重复或变化标记错误")
            seen.add(key)
            if count and not count.isdecimal():
                raise ValueError(f"镜{shot} 数量需为非负整数")
            if hand not in ("", "左", "右", "双", "无"):
                raise ValueError(f"镜{shot} 手应填左、右、双、无或留空")
            if count and int(count) == 0 and hand in ("左", "右", "双"):
                raise ValueError(f"第{reader.line_num}行 镜{shot} {actor} {prop}数量为零却指定持有手")
            yield shot, actor, prop, reset, {"手": hand, "数量": int(count) if count else ""}
    except csv.Error as error:
        raise ValueError(f"分镜 CSV 格式错误：{error}") from error
    if not seen:
        raise ValueError("缺少分镜")


def inspect_segment(lines, source, state, *, shot_count=None):
    """Commit a segment only after all rows validate, so callers can safely retry."""
    pending = state.copy()
    changes = []
    rows = list(records(lines, shot_count=shot_count))
    # Keep original labels in CLI output and preserve file order for named shots.
    if shot_count is not None or all(row[0].isdecimal() for row in rows):
        rows.sort(key=lambda row: int(row[0]))
    for shot, actor, prop, reset, values in rows:
        for field, value in values.items():
            item = (actor, prop, field)
            if reset in ("是", field):
                pending.pop(item, None)
            if value == "":
                continue
            if item in pending:
                origin, prev, old = pending[item]
                if old != value:
                    changes.append(dict(actor=actor, prop=prop, field=field,
                                        previous_source=origin, previous_shot=prev, previous=old,
                                        source=source, shot=shot, current=value))
            pending[item] = (source, shot, value)
    state.clear()
    state.update(pending)
    return changes


def describe(change, qualified=False):
    def location(source, shot):
        prefix = source + " " if qualified else ""
        return prefix + shot

    a = location(change["previous_source"], change["previous_shot"])
    b = location(change["source"], change["shot"])
    return (f"镜{a}→{b} {change['actor']} {change['prop']} "
            f"{change['field']} {change['previous']}→{change['current']}")


def check(lines):
    """Single-file compatibility API."""
    return [describe(issue) for issue in inspect_segment(lines, "", {})]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", type=Path, nargs="*")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--json", action="store_true", help="输出结构化差异及前后文件名")
    args = parser.parse_args()
    if args.test:
        if args.files or args.json:
            parser.error("--test 单独使用")
        if not __debug__:
            parser.error("请关闭 Python 优化选项后运行自测")
        test()
        return 0
    if not args.files:
        parser.error("请提供至少一个 CSV 文件")
    state, issues = {}, []
    for path in args.files:
        try:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                issues.extend(inspect_segment(stream, str(path), state))
        except (OSError, ValueError) as error:
            print(f"{path}：{error}", file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps(issues, ensure_ascii=False))
    else:
        print("\n".join(describe(x, len(args.files) > 1) for x in issues) or "未发现变化")
    return int(bool(issues))


def test():
    base = [",".join(FIELDS), "01,秦明,狼牙棒,右,1,"]
    for line, n in [("02,秦明,狼牙棒,左,2,", 2), ("02,秦明,狼牙棒,右,2,", 1),
                    ("02,秦明,狼牙棒,左,1,", 1), ("02,秦明,狼牙棒,左,2,是", 0),
                    ("02,花荣,狼牙棒,左,2,", 0), ("02,秦明,枪,左,2,", 0),
                    ("02,秦明,狼牙棒,,0,", 1)]:
        assert len(check(base + [line])) == n
    assert len(check(base + ["02,秦明,狼牙棒,,,", "03,秦明,狼牙棒,左,1,"])) == 1
    for line in [base[1], "02,秦明,枪,左,-1,", "03,秦明"]:
        try:
            check(base + [line])
        except ValueError:
            continue
        raise AssertionError(line)
    print("11 checks passed")


if __name__ == "__main__":
    sys.exit(main())
