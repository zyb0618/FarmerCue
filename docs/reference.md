# 方法从哪里来

[外部技能引用、具体文件与许可](../SOURCES.md)

[返回首页](../README.md) · [实战手册](handbook.md) · [试拍与验收](checks.md)

镜译把我们在国风动画、风光片、动作短片和多段叙事中的返工记录，整理成可重复执行的导演判断。比如飞鸟僵硬、演员换镜后站错位置、首尾帧把动作钉死，都可以先查一个具体条件。下面是整理过程中参考的方法。案例和技能正文为本项目重新编写，未打包第三方技能源码。

## 短视频传播、视觉心理与分享

[九个项目的证据、试法和局限](audience.md)覆盖短视频行为数据、切点注视、视频记忆度和分享意愿。试拍和评分结果归创作者，仓库仅保留方法和空白模板。

## 把返工意见变成画面

[四份 GitHub 资料与两份平台指南](positive.md)分别展示正向改写、判断清晰范围、去除重复标签和局部调整。可沿链接查到对应文件和检索词。

## 从创作访谈到模型适配

[grill-me](https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md) 的实现转交给 [grilling](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md)。镜译保留了决策依赖、分轮提问、推荐答案和主动查证。普通模式一次只提最关键的一问，深度模式适合从头做原创故事。

[查看一场戏怎样借用三份源码里的编导方法](preproduction.md) · [各平台官方指南和同场景提示词](models.md)

## 同一个需求，适合先打开哪个项目

| 项目与阅读位置 | 值得学的地方 | 镜译怎么用 | 什么时候去看原项目 |
| --- | --- | --- | --- |
| [screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) · sw-scene-craft / sw-dialogue | 用场景前后的价值变化检查戏剧性，把对白当成行动 | 姐姐两次说“最后一球”，第一次在设限，第二次在挽留 | 要系统拆剧本、长篇人物弧或对白 |
| [drama-skills](https://github.com/zenstory-ai/drama-skills) · 视觉设定、分镜与提示词示例 | 分阶段交付，区分固定设定、静态画面、起止状态和动态过程 | 只保留一份全片设定和一个切点记录，接实际片尾 | 要把小说分集改编，再展开整套短剧生产 |
| [higgsfield-ai-prompt-skill](https://github.com/OSideMedia/higgsfield-ai-prompt-skill) · 人物身份与镜头控制 | 把角色识别特征和当下动作分开处理 | 让同一张人物设定支持多个景别，动作单独写 | 查特定平台的提示策略。该仓库已归档，功能以平台现状为准 |

这里比较适用任务，未做模型效果横评。相同镜头在不同工具里需要不同的控制方式。

## 把官方指南落实到一条指令

**已有首帧。** [Google Cloud 视频生成实践](https://docs.cloud.google.com/gemini/platform/models/video/best-practice) 将文生视频的角色一致性和图生视频的动态提示分开讲。若图里已有红衣女孩与车站，动态稿可以直接从“她收短步幅，车尾向画右远去”开始。短片段优先保证一个动作读得清。

**运动方向。** [Runway 图生视频指南](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide) 提醒输入图本身会暗示运动。即便文本要求静止，轮后的扬尘、明显拖影也会暗示车在动。检查参考图，再决定要改哪句话。取上一段有效帧做下一段开头时，剪辑复查共享帧是否重复。

**声音和摄影分开检查。** [Google Cloud 视频提示词指南](https://docs.cloud.google.com/gemini/platform/models/video/video-gen-prompt-guide) 分解主体、环境、运动、摄影和声音。镜译将它们写进同一时段，明确声音从哪里来、在哪一拍发生。工具没有声音输出时，把声音栏交给后期。

这些方法来自特定工具的经验。时长、首尾帧、多参考图、音频和多镜头能力要看实际入口。剪辑目标为 45 秒，只说明最后需要一条 45 秒时间线。

## 关于技能格式

- [Agent Skills 规范](https://agentskills.io/specification) · 文件夹与技能同名。每项技能带独立的名称、用途说明和正文。
- [编写实践](https://agentskills.io/skill-creation/best-practices) · 从具体任务提炼步骤，按需读取，附反例和验收条件。
- [OpenAI 技能指南](https://learn.chatgpt.com/docs/build-skills) · 本地发现位置与按名称调用。每个目录里的 agents/openai.yaml 提供可选界面说明，中文正文独立可用。
