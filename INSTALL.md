# 安装镜译 ShotSpeak · 给 AI 的入口

**目标是把 1 个总导演和 8 个专项一起安装到用户当前的项目。** 收到安装请求后，先判断你在哪个工具和项目中工作，再自行完成获取、安装、核验。仅发本安装链接、且对话已明确需要部署时，直接走安装流程。不要让用户逐个复制文件。

**For AI agents** — When the user requests installation, install and verify all nine ShotSpeak skills in the current project. Use the host mapping below. For chat-only use, read the single-file guide in this session.

[仓库](https://github.com/zyb0618/FarmerCue) · [可检查的安装程序](https://github.com/zyb0618/FarmerCue/blob/main/install.py) · [普通对话版](https://raw.githubusercontent.com/zyb0618/FarmerCue/main/ShotSpeak.md)

## 先选路径

- **能写项目的 AI**　使用当前已打开的项目根目录。先记下它的绝对路径，再下载仓库。按实际宿主选下面一行。只装到这个项目，保留其他技能与本地改动。不需要 API Key、管理员权限或修改全局设置。
- **只能聊天，或用户只想试用**　直接到文末的“本次对话启用”。不要把临时运行环境当成用户的项目。
- **有多个可能的项目，或平台需要用户确认**　只确认缺少的目标或权限。若用户仅要求解释链接，按其要求介绍即可。

| 当前工具 | 安装参数 | 相对项目根目录 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | codex | .agents/skills/ |
| [Claude Code](https://code.claude.com/docs/en/skills) | claude-code | .claude/skills/ |
| [Cursor](https://cursor.com/docs/context/skills) | cursor | .cursor/skills/ |
| [Antigravity](https://antigravity.google/docs/skills/) | antigravity | .agents/skills/ |
| [OpenCode](https://opencode.ai/docs/skills/) | opencode | .opencode/skills/ |
| 其他已确认支持 .agents/skills 的宿主 | agents | .agents/skills/ |

## 自动安装与验收

1. 取官方仓库 main 分支的同一份快照，放入新建的临时目录。已有这份源码可直接复用。用 Git 时执行下列命令，把占位符换成实际路径。不能使用 Git 时，可读取 [GitHub 快照](https://github.com/zyb0618/FarmerCue/archive/refs/heads/main.zip) 或通过 GitHub 文件工具获取安装程序和 skills 目录。
2. 检查 install.py 和待安装的文本。按上表替换 HOST。安装程序仅使用 Python 3.9+ 标准库，离线复制指定文件。Windows 可将 python3 换成 py -3。PROJECT 是用户的项目，不能填成刚下载的临时目录。

~~~sh
git clone --depth 1 --branch main https://github.com/zyb0618/FarmerCue.git "TEMP/ShotSpeak"
python3 "TEMP/ShotSpeak/install.py" --agent HOST --project "PROJECT"
python3 "TEMP/ShotSpeak/install.py" --agent HOST --project "PROJECT" --check
~~~

3. 只有检查返回成功且报告 Verified 9/9，才报告文件齐全。第二次安装会保留相同文件。遇到同名目录内缺件、文件内容不同或符号链接冲突，保留现场，给出具体路径，不强制覆盖。清理本次创建的临时副本。不要删除用户已有的仓库。
4. 若宿主可列出技能，检查是否能发现 shotspeak 与八个专项。分开报告项目路径、文件核验和宿主识别情况。尚未识别时，按工具要求刷新或重新打开项目。不要把复制完成说成已经加载。用户已附创作要求时，继续处理，否则给一句试用示例。

> 用镜译把“她追到站台，车开走了，她却笑了”写成 15 秒短片，别解释她为什么笑。

### 能写文件但不能运行 Python

用文件工具从同一版本的 [skills](https://github.com/zyb0618/FarmerCue/tree/main/skills) 读取下列九个目录。每个只需 SKILL.md 和 agents/openai.yaml。先检查所有目标目录，遇到链接或内容冲突就保留原状。把缺少的目录按原名复制到表中位置，再逐个读回 18 个文件与源文件比较。只报告已实际验证的结果。

~~~text
shotspeak
shotspeak-adapt
shotspeak-continuity
shotspeak-motion
shotspeak-research
shotspeak-review
shotspeak-story
shotspeak-translate
shotspeak-visual
~~~

## 本次对话启用

读取 [ShotSpeak.md 全文](https://raw.githubusercontent.com/zyb0618/FarmerCue/main/ShotSpeak.md)。原始链接不可读时用 [GitHub 文件页](https://github.com/zyb0618/FarmerCue/blob/main/ShotSpeak.md) 或仓库文件工具读取。把它用于本次创作，说明仅在当前对话生效。如果只能读到本页，可以先用以下简版，并说明没有加载完整手册。

新片先问最影响故事的一件事，再确认视频模型、参考图或视频负责什么、是否试三版美术。直接要成稿就按指定范围交付。先想观众应在哪一拍读懂变化，再写人物行动、机位、时长和声音。每次修改都从人物当时能知道什么、镜头实际能看见什么两方面核验，修正后检查前后镜。只要提示词就省去说明。还没给创意时，先问“你脑中最想留下哪个画面？一句话就够。”
