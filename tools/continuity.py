"""分镜道具连续性检查。python continuity.py shots.csv 或 --test
UTF-8 CSV 示例（每人每件道具一行，手和数量可留空，主动变化填 是）：
镜号,人物,道具,手,数量,主动变化
01,秦明,狼牙棒,右,1,
02,秦明,狼牙棒,左,2,
03,秦明,狼牙棒,右,1,是
退出码 0 正常，1 发现变化，2 输入错误。仅检查显式记录。
"""
import csv
import sys

FIELDS = "镜号,人物,道具,手,数量,主动变化".split(",")


def check(lines):
    """Reject incomplete CSVs instead of silently accepting a truncated final row."""
    try:
        return _check(lines)
    except csv.Error as error:
        raise ValueError(f"分镜 CSV 格式错误：{error}") from error


def _check(lines):
    reader = csv.DictReader(lines, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("表头应为 " + ",".join(FIELDS))
    state, seen, warnings = {}, set(), []
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"第{reader.line_num}行列数错误")
        shot, actor, prop, hand, count, reset = (row[k].strip() for k in FIELDS)
        key = (shot, actor, prop)
        if not all(key) or key in seen or reset not in ("", "是", "否"):
            raise ValueError(f"第{reader.line_num}行缺项、重复或变化标记错误")
        seen.add(key)
        if count and not count.isdecimal():
            raise ValueError(f"镜{shot} 数量需为非负整数")
        if hand not in ("", "左", "右", "双", "无"):
            raise ValueError(f"镜{shot} 手应填左、右、双、无或留空")
        if count and int(count) == 0 and hand in ("左", "右", "双"):
            raise ValueError(f"第{reader.line_num}行 镜{shot} {actor} {prop}数量为零却指定持有手")
        for field, value in (("手", hand), ("数量", int(count) if count else "")):
            item = (actor, prop, field)
            if reset == "是":
                state.pop(item, None)
            if value == "":
                continue
            if item in state:
                prev, old = state[item]
                if old != value:
                    warnings.append(f"镜{prev}→{shot} {actor} {prop} {field} {old}→{value}")
            state[item] = (shot, value)
    if not seen:
        raise ValueError("缺少分镜")
    return warnings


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
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    if sys.argv[1] == "--test":
        test()
    else:
        try:
            with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
                issues = check(f)
        except (OSError, ValueError, csv.Error) as error:
            print(error, file=sys.stderr)
            sys.exit(2)
        print("\n".join(issues) or "未发现变化")
        sys.exit(int(bool(issues)))
