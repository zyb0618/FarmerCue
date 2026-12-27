# 安装镜译 ShotSpeak · 给 AI 的入口

**目标是把 1 个总导演和 8 个专项一起安装到用户当前的项目。** 收到安装请求后，先判断你在哪个工具和项目中工作，再自行完成获取、安装、核验。仅发本安装链接、且对话已明确需要部署时，直接走安装流程。不要让用户逐个复制文件。

**For AI agents** — When the user requests installation, install and verify all nine ShotSpeak skills in the current project. Use the host mapping below. For chat-only use, read the single-file guide in this session.

[仓库](https://github.com/zyb0618/FarmerCue) · [可检查的安装程序](install.py) · [普通对话版](ShotSpeak.md)

使用当前有权访问仓库的 GitHub 会话、仓库文件工具或已授权的本地克隆。若链接返回 404，先试已授权的仓库文件工具或本地副本。若都无法读取，说明无法核实访问权限，请用户通过宿主授权或指定已有副本。不要索要或发送密码、令牌、密钥，也不要改用公开镜像。

## 先选路径

- **能写项目的 AI**　使用当前已打开的项目根目录。先记下它的绝对路径，再获取源码。按实际宿主选下面一行。只装到这个项目，保留其他技能与本地改动。不需要 API Key、管理员权限或修改全局设置。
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

**使用私有源码时，写入前先检查目标。** 优先使用独立的本地项目或获准使用源码的私有项目。若目标会公开同步，先把私有文件与公开内容隔离。不要自动暂存、提交或推送安装文件。安装器只复制文件，不会改动 Git 配置。

1. 从官方仓库 main 分支取同一版本的源码。已有授权克隆时，跳过第一条命令，把 `TEMP/ShotSpeak` 换成克隆根目录。否则用已授权的 Git 在目标项目之外新建临时副本。克隆不可用时，用有权限的 GitHub 会话下载仓库 ZIP，或让仓库文件工具锁定 main 当前提交，读取 [install.py](install.py) 和 [skills](skills) 目录，按原目录结构保存。
2. 检查 install.py 和待安装的文本。按上表替换 HOST。安装程序仅使用 Python 3.9+ 标准库，离线复制指定文件。Windows 可将 python3 换成 py -3。PROJECT 是用户的项目，不能填成刚下载的临时目录。

~~~sh
git clone --depth 1 --branch main https://github.com/zyb0618/FarmerCue.git "TEMP/ShotSpeak"
python3 "TEMP/ShotSpeak/install.py" --agent HOST --project "PROJECT"
python3 "TEMP/ShotSpeak/install.py" --agent HOST --project "PROJECT" --check
~~~

3. 只有检查返回成功且报告 Verified 9/9，才报告文件齐全。第二次安装会保留相同文件。遇到同名目录内缺件、文件内容不同或符号链接冲突，保留现场，给出具体路径，不强制覆盖。清理本次创建的临时副本。不要删除用户已有的仓库。
4. 若宿主可列出技能，检查是否能发现 shotspeak 与八个专项。分开报告项目路径、文件核验和宿主识别情况。尚未识别时，按工具要求刷新或重新打开项目。不要把复制完成说成已经加载。用户已附创作要求时，继续处理，否则按下节主动介绍。

> 用镜译把“她追到站台，车开走了，她却笑了”写成 15 秒短片，别解释她为什么笑。

### 能写文件但不能运行 Python

用文件工具从同一版本的 [skills](https://github.com/zyb0618/FarmerCue/tree/main/skills) 读取下列九个目录。每个包含 SKILL.md 和 agents/openai.yaml，总导演另含 scripts/check_delivery.py。先检查所有目标目录，遇到链接或内容冲突就保留原状。把缺少的目录按原名复制到表中位置，再逐个读回 19 个文件与源文件比较。只报告已实际验证的结果。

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

## 安装完成后主动引导

所有安装路径均适用。先说明核验结果和生效范围。没有创作任务时，主动说明输入、用途、步骤和一条可复制的用法，再问想新拍还是改片。只介绍已核实可用的能力。仅在对话中读取手册时也说明有效范围。静默安装没有回调时，首次调用再介绍。已介绍过或用户要求直接出稿时跳过。

> 给我一句灵感、一张参考图或一段试片。我能帮你定拍法、排分镜、写生成提示词，拿到试片后还能逐镜找问题。你可以从任一步开始，比如「用这张首帧设计 15 秒雨夜追逐，只给提示词」。

## 记录与版本

0.13.0 新增[最终 TXT 检查](docs/delivery.md)，核对总导演的 scripts/check_delivery.py，安装后可用 --help 检查入口。0.12.0 新增可灵 4.5 分镜板首帧试法。总导演、模型适配和单文件版均可查找“第二帧硬切”。九项技能都含有「短视频传播与作者试评」、「交稿前 · 正向改写」和个人 Harness² v1.1。检查更新时核对每份 SKILL.md 的这三处内容。总导演和单文件版应包含「有选项就让作者点」和「先选画面，再排时间」。本版沿用「45 秒选片评分 v0.10」，总导演、审片与单文件版应各有一份。项目记录单独保存在创作目录。若本地仍为旧版，先保留个人修改和原目录，确认替换范围后再更新。不要用空模板覆盖已有的 LESSONS.md。

## 本次对话启用

用当前有权访问的 GitHub 会话打开 [手册全文](https://github.com/zyb0618/FarmerCue/blob/main/ShotSpeak.md)，或用仓库文件工具、本地克隆读取同一仓库根目录的 [ShotSpeak.md](ShotSpeak.md)。把它用于本次创作，说明仅在当前对话生效。如果只能读到本页，可以先用以下简版，并说明没有加载完整手册。

续作先恢复本片可用记录。收到反馈时保住满意的版本，试一处改动，比较结果和副作用，失败则退回。单次结果不升为通用经验。新片先问最影响观众感受的一件事，再确认视频模型、参考图或视频负责什么、是否试三版美术。有明确候选时优先用原生可点击选项，互斥单选，兼容多选，可自由补充。纯文字支持组合编号。只问未定项，直接要成稿就按指定范围交付。独立原创短视频不足 3 分钟默认以有张力的片段和留白组织，成片 3 分钟及以上才考虑完整故事。明确用途和已有剧本优先。检查第一眼、预期变化和延长片长的理由。作者试评先交作品，评分和取舍留给作者。先想观众应在哪一拍读懂变化，再写人物行动、机位、时长和声音。每次修改都从人物当时能知道什么、镜头实际能看见什么两方面核验，修正后检查前后镜。交稿只写希望看见和听见的结果，删去项留在审稿依据里。每份独立输入内同一范围的同义要求合并一次，轻调保住原有动势，台词原文照录。只要提示词就省去说明。还没给创意时按上文主动引导。
