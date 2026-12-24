<div align="center">

# 镜译 · ShotSpeak

**把一句大白话，变成一场拍得出来的戏。**

中文 AI 短片导演技能包　·　1 位总导演　/　8 项专项技能　/　纯文本

[直接给 AI 的单文件版](ShotSpeak.md)　 ·　 [如何使用](#如何使用)　 ·　 [实战案例](#实战案例)　 ·　 [English](README.en.md)

</div>

**v0.2**　[创作访谈与调研](docs/preproduction.md) · [SVG 调度图](docs/blocking.svg) · [节奏张力表](docs/preproduction.md#04-把时间留给看懂的那一拍) · [同场戏，换模型怎么写](docs/models.md)

![雨天的公交站，穿红外套的女孩追着一辆正在驶远的公交车](assets/rain.webp)

> 傍晚下着小雨。女孩跑到车站，公交车刚好开走了。她停下来，笑了一下。

**导演会把摄影机留给谁？**

跟车走，观众看见的是女孩越来越小。留在站台，观众能看见她拦车的手怎么收回来。这一版选后者。

| 时间 | 给演员的动作 | 摄影机与声音 |
| --- | --- | --- |
| 0–4 秒 | 女孩朝画右追车，抬起手 | 中全景平行跟拍，让她和车尾同框。鞋底踩过薄水 |
| 4–9 秒 | 车尾离开画右。她收短最后两步，手还悬在空中 | 摄影机比她晚半步停下。引擎退远，棚顶的雨声重新清楚起来 |
| 9–15 秒 | 她顺势用那只手捋开湿刘海，低头笑了一下 | 切侧面近景，留住那口没喘匀的气。水珠从发梢落下时切出 |

这就是**导演翻译器**做的事。把“有点尴尬，又有点可爱”翻译成一只不知该往哪儿放的手。想试试另一种笑法？[给她加一个踩水的搭档 →](docs/handbook.md)

## 如何使用

### 方式一　直接发给 AI

1. 打开 [ShotSpeak.md](ShotSpeak.md)，点击 GitHub 的 **Raw** 或下载原文件。手机也可以复制正文。
2. 把这一个文件上传到能读附件的对话 AI，或把全文粘进新对话。只发网址时，先确认对方能读取链接。
3. 紧接着发你的想法。下面这句可以直接试。

~~~text
请按附件《镜译》工作。15 秒，竖屏，固定机位。
旧书店明天就要关门。老板下班时把门口的牌子翻到了“营业中”。
不加旁白，不解释原因。先给分镜，再给可直接复制的视频提示词。
~~~

**第一次说“我有一个点子”时，镜译会先问你。** 例如“老板把牌子翻过来，你希望大家觉得他还舍不得走，还是觉得他已经做了决定？”它会给一个推荐和理由，等你回答。说“深度访谈”可以逐轮推敲，说“按你的建议直接出稿”可以跳过。

不熟悉术语就照平时说话。只知道一个画面也可以。已有首帧就一起发，标清“这是实际第一帧”或“这张只参考画风”。同一对话可以接着说“只改最后两秒，前面的动作都留着”。

> 普通聊天把文件作为本次对话的创作说明。支持 Agent Skills 的工具还能按名称发现和使用各项技能。镜译交付文字方案，实际出片需要另用视频工具。基础写作无需联网。核对最新模型、查公开提示词需要宿主支持访问资料。SVG 可作为图纸文件或源码交付。

### 方式二　把技能放进项目

在支持本地技能的 Codex 项目中，把 [skills](skills) 下需要的文件夹复制到项目的 `.agents/skills/` 下。保留各文件夹和内部的 `SKILL.md`。只装一个也能用。若已装同名版本，先检查差异，避免重复。

<details>
<summary>用命令行安装全部九项（macOS / Linux，项目根目录执行）</summary>

~~~sh
(
  set -e
  src=$(mktemp -d)
  git clone --depth 1 https://github.com/zyb0618/FarmerCue.git "$src/ShotSpeak"
  mkdir -p .agents/skills
  for dir in "$src"/ShotSpeak/skills/shotspeak*; do
    target=".agents/skills/$(basename "$dir")"
    if [ -e "$target" ]; then
      printf '已存在，跳过 %s\n' "$target"
    else
      cp -R "$dir" .agents/skills/
    fi
  done
)
~~~

重新打开项目，查看技能列表。若只有普通文件读取能力，直接指定“请读取 skills/shotspeak/SKILL.md 完成以下需求”。其他宿主按各自的技能目录约定放置。

</details>

~~~text
$shotspeak 把“弟弟还想再踢一球”做成 45 秒手绘短片，分三段，结尾要有回味。
$shotspeak-translate 把“人很多，他却很孤独”写成一镜到底的导演指令，只给正文。
$shotspeak-review 这段尾帧突然暗了，只改光线，动作和构图都不要动。
~~~

## 该给 AI 哪个文件

不确定就选总导演。它根据任务挑选所需方法，统一输出一份稿子。专项可单独使用。能否自动加载其他文件取决于宿主，单文件版已包含全部方法。

| 技能 | 适合这样开口 | 你会得到 |
| --- | --- | --- |
| **[总导演](skills/shotspeak/SKILL.md)** | “帮我把这个点子拍成短片。” | 创作访谈、调研、图表、分镜和生成稿 |
| [创作调研](skills/shotspeak-research/SKILL.md) | “先查别人怎么拍、怎么写，哪些地方容易翻车？” | 来源、写法比较、取舍与验证点 |
| [模型与参考适配](skills/shotspeak-adapt/SKILL.md) | “同一场戏从首尾帧改成全能参考。” | 素材放法、版本限制和重写后的指令 |
| [导演翻译器](skills/shotspeak-translate/SKILL.md) | “想要压迫感，但别让人吼。” | 具体的距离、遮挡、表演和声音 |
| [短片编剧](skills/shotspeak-story/SKILL.md) | “画面挺美，故事没意思。” | 情绪转折、节奏张力表和曲线 |
| [美术与首尾帧](skills/shotspeak-visual/SKILL.md) | “第一张是首帧，第二张只学用色。” | 参考图分工、构图和下一拍的空间 |
| [动作与运镜](skills/shotspeak-motion/SKILL.md) | “这只鸟飞得像被拖走的贴纸。” | 动力变化、镜头路径和同步声 |
| [连续性与接戏](skills/shotspeak-continuity/SKILL.md) | “上一段球已经传过去了，怎么接？” | SVG 调度图、视线、道具和接续动作 |
| [审片与返工](skills/shotspeak-review/SKILL.md) | “只修结尾，保留其他优点。” | 局部替换稿、原因假设和验收方法 |

## 写提示词前，先看两张图

同一个雨天故事，如果你允许给女孩加一个玩伴，站位和节奏都会变。先用图把两件事说清楚。女孩看不看得见男孩的鞋？她在哪一刻才不再惦记公交车？

| 画面里谁看谁 | 什么时候让动作慢下来 |
| --- | --- |
| ![双人调度](docs/blocking.svg) | ![节奏张力](docs/tension.svg) |
| [放大看调度图](docs/blocking.svg) | [放大看节奏图](docs/tension.svg) |

完整创作会为当前故事重画这两张图。它们用于导演沟通，不能直接塞进视频首帧槽。只要成稿或局部修订时可以省略。

**[看一次完整访谈和三份编导方法怎么配合 →](docs/preproduction.md)**　·　**[看可灵、Seedance、Veo、Runway 及 Midjourney 的对照写法 →](docs/models.md)**

## 和其他方法有什么区别

**从口语开始，也能从一次失败开始。** 你可以只修某个动作。看不见原片时，审片技能会把猜测与证据分开。每轮保留满意的部分，给出能回到画面上检查的一条改动。

**让图和文字各管一件事。** 文生视频要交代人、景与光。已经有真实首帧时，优先写从当前姿态出发的动作。多段接戏以上一段实际成片为准，避免第二次递出同一件东西。

**题材和画风由作者决定。** 示例偏东方手绘，指令也适用实拍、动画和风光片。用户没有指定时，以单场 15 秒、横屏满幅、同步环境声和动作声、无配乐起稿。任何一项都能改。

| 如果主要想做…… | 建议先看 |
| --- | --- |
| 先把模糊计划问清楚 | [grill-me](https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md) |
| 系统打磨剧本与对白 | [screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) |
| 小说改编、分集生产和短剧流程 | [drama-skills](https://github.com/zenstory-ai/drama-skills) |
| 研究具体平台的镜头预设和提示策略 | [higgsfield-ai-prompt-skill](https://github.com/OSideMedia/higgsfield-ai-prompt-skill)（已归档） |
| 一句话变分镜，或补救一条已经拍偏的短片 | [镜译单文件版](ShotSpeak.md) |

[参考来源与方法取舍](docs/reference.md) · 这里比较任务范围，未做效果排名。

## 实战案例

- **[15 秒《雨停之前》](docs/handbook.md)**　同一句追车故事，两种演法。拆开五个镜头，给出首帧、尾帧、完整提示词和三次水声的设计。
- **[45 秒《最后一球》](docs/field-notes.md#试拍最后一球)**　分三段拍完一场姐弟对戏。两句一模一样的“最后一球”，意思为什么变了？
- **[四次返工](docs/field-notes.md)**　飞鸟匀速漂移、踢球变成轻功、门窗换位、片尾骤暗。
- **[十二道测试题](docs/checks.md)**　拿自己的模型试，先检查有没有改掉作者的意思。

---

**Yibo · 从一帧到一部短片**　/　ShotSpeak 0.2　/　封面为 AI 生成的故事示意图。
