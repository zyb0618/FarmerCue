"""Build the single-file edition from the independently usable director modules."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDER = ("shotspeak",) + tuple(
    "shotspeak-" + part
    for part in "translate story visual motion continuity review research adapt".split()
)
INTRO = """# 镜译 ShotSpeak 0.13.0 · AI 短片导演工作手册

直接按本次请求创作。没有题目时按第 00 节介绍用法。已有创意就从未确认的条件开始。明确要求出稿或只修一处时直接做。

先读第 00 节，再按需读专项。通用的片长选择、选片量表、核验和交付方式遵循第 00 节。专项只补本环节的判断。示例供理解拍法，换题材重新选动作、空间和声音。离线时区分已有经验与待验证项。

**00 总导演　/　01 导演翻译器　/　02 编剧　/　03 美术与首尾帧　/　04 动作与运镜　/　05 连续性　/　06 审片与返工　/　07 创作调研　/　08 模型适配**"""


def source(name):
    raw = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8-sig")
    opening, _, remainder = raw.partition("\n")
    metadata, closing, body = remainder.partition("\n---\n")
    if opening != "---" or not closing:
        raise ValueError(f"Invalid front matter in {name}")
    if f"name: {name}" not in metadata.splitlines():
        raise ValueError(f"Unexpected module name in {name}")
    heading, _, content = body.strip().partition("\n")
    if not heading.startswith("# ") or not heading[2:].strip() or not content.strip():
        raise ValueError(f"Expected a title and content in {name}")
    return body.strip()


def render():
    parts = [INTRO]
    # Limit paragraph sharing to these cross-module rules. Keep examples intact.
    prefixes = ("**完整视频提示词交付**", "**先看成片总长。**", "**片段怎么接。**", "每版交付前都查两项。")
    shared = set()
    references = []
    rubric = None
    for number, name in enumerate(ORDER):
        heading, body = source(name).split("\n", 1)
        marker = "### 45 秒选片评分 "
        count = sum(line.startswith(marker) for line in body.splitlines())
        if name in ("shotspeak", "shotspeak-review") and count != 1:
            raise ValueError(f"Expected exactly one review rubric in {name}")
        if count:
            start = 0 if body.startswith(marker) else body.index("\n" + marker) + 1
            end = body.find("\n\n## ", start)
            if end == -1:
                end = len(body)
            if number == 0:
                rubric = body[start:end]
            elif body[start:end] == rubric:
                body = body[:start] + "需要评分时用第 00 节的选片量表。" + body[end:]
            else:
                raise ValueError(f"Review rubric differs from the director rubric in {name}")
        blocks = [f"# {number:02d}　{heading[2:]}　·　{name}"]
        for block in body.strip().split("\n\n"):
            if number and block.startswith("**外部参考（方法与案例）。**"):
                references.append(f"**{name}**　{block}")
                continue
            if block.startswith(prefixes + ("安装核验后或首次单独调用",)):
                if block in shared:
                    continue
                shared.add(block)
            blocks.append(block)
        parts.append("\n\n".join(blocks))
    if references:
        parts.append("\n\n".join(["## 专项方法索引", *sorted(references)]))
    return "\n\n---\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check without writing")
    args = parser.parse_args()
    output = ROOT / "ShotSpeak.md"
    text = render()
    if args.check:
        if text != output.read_text(encoding="utf-8"):
            raise SystemExit("Run python tools/build_handbook.py to refresh ShotSpeak.md")
    else:
        output.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
