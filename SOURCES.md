# 镜译的外部方法与引用

本表记录技能与工具方法的上游阅读位置。链接固定到本次核对的提交，并不代表早期首次阅读的版本。本轮新增第 5、6 项方法，使用镜译自己的文字和案例，未引入第三方运行依赖。上游许可适用于相应上游材料。研究数据与平台指南另见[传播研究](docs/audience.md)、[正向改写](docs/positive.md)及[方法说明](docs/reference.md)。

| 序号 | 上游与文件 | 许可文件 | 参考内容 | 对应模块 |
|---|---|---|---|---|
| 1 | [mattpocock/skills](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/grilling/SKILL.md) · skills/productivity/grilling/SKILL.md | [MIT](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/LICENSE) | 深度访谈按决策依赖提问 | shotspeak |
| 2 | [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills/blob/81110874ee98d4415f86efb8310e06b0e778e2d9/plugins/screenwriting/skills/sw-scene-craft/SKILL.md) · plugins/screenwriting/skills/sw-scene-craft/SKILL.md | [MIT](https://github.com/jtydhr88/screenwriting-skills/blob/81110874ee98d4415f86efb8310e06b0e778e2d9/LICENSE) | 检查一场戏前后的关系变化 | shotspeak、shotspeak-story |
| 3 | [zenstory-ai/drama-skills](https://github.com/zenstory-ai/drama-skills/blob/fd7aaa78515c11b13c53f8fffd3ad07f5dd19a25/skills/short-drama-storyboard/SKILL.md) · skills/short-drama-storyboard/SKILL.md | [MIT](https://github.com/zenstory-ai/drama-skills/blob/fd7aaa78515c11b13c53f8fffd3ad07f5dd19a25/LICENSE) | 分开固定设定与镜头起止状态 | shotspeak、shotspeak-continuity、shotspeak-motion、shotspeak-visual |
| 4 | [OSideMedia/higgsfield-ai-prompt-skill](https://github.com/OSideMedia/higgsfield-ai-prompt-skill/blob/e90ed07753b879bb6be157a7cb12e3043a2cbe6f/SKILL.md) · SKILL.md | [MIT](https://github.com/OSideMedia/higgsfield-ai-prompt-skill/blob/e90ed07753b879bb6be157a7cb12e3043a2cbe6f/LICENSE) | 区分素材用途和角色身份 | shotspeak、shotspeak-adapt、shotspeak-visual |
| 5 | [anthropics/skills](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/agents/comparator.md) · skills/skill-creator/agents/comparator.md | [Apache-2.0](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/LICENSE.txt) | 比较版本时分开任务完成度与表现质量 | shotspeak、shotspeak-review |
| 6 | [AcademySoftwareFoundation/OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO/blob/8d601ce3c8591942306ffb65d46acddec9c6fb7b/docs/tutorials/otio-timeline-structure.md) · docs/tutorials/otio-timeline-structure.md | [Apache-2.0](https://github.com/AcademySoftwareFoundation/OpenTimelineIO/blob/8d601ce3c8591942306ffb65d46acddec9c6fb7b/LICENSE.txt) | 核算叠化两侧素材余量 | shotspeak、shotspeak-continuity |
| 7 | [black-forest-labs/skills](https://github.com/black-forest-labs/skills/blob/8907d515b0ac270a988ec7a239add81ee13d6cba/skills/flux-image-best-practices/AGENTS.md) · skills/flux-image-best-practices/AGENTS.md | [MIT](https://github.com/black-forest-labs/skills/blob/8907d515b0ac270a988ec7a239add81ee13d6cba/LICENSE) | 把限制改写成目标画面 | shotspeak-translate、shotspeak-visual |
| 8 | [uniqaiapp/video-director](https://github.com/uniqaiapp/video-director/blob/ad6988e4a50e41784f95a5834688939015f37d51/SKILL.md) · SKILL.md | [MIT](https://github.com/uniqaiapp/video-director/blob/ad6988e4a50e41784f95a5834688939015f37d51/LICENSE) | 从失败结果定位局部改动 | shotspeak-research、shotspeak-review、shotspeak-translate |
| 9 | [SkillMedev/creator-studio](https://github.com/SkillMedev/creator-studio/blob/21980fd85666053f4385fbf254bf960f03d34279/skills/video-hook-writer/SKILL.md) · skills/video-hook-writer/SKILL.md | [MIT](https://github.com/SkillMedev/creator-studio/blob/21980fd85666053f4385fbf254bf960f03d34279/LICENSE) | 分别试开场画面与声音 | shotspeak-research |
| 10 | [imagineVid/Awesome-kling-3-0-prompts-and-skills](https://github.com/imagineVid/Awesome-kling-3-0-prompts-and-skills/blob/badc67cad3b33461bde6f34c331156381def43f5/README.md) · README.md | [CC BY 4.0](https://github.com/imagineVid/Awesome-kling-3-0-prompts-and-skills/blob/badc67cad3b33461bde6f34c331156381def43f5/LICENSE) | 单镜头计时示例，仅供研究 | shotspeak-motion、shotspeak-research |
| 11 | [mobcat40/ComfyUI-PromptChain](https://github.com/mobcat40/ComfyUI-PromptChain/blob/dcc31e4eaec61633a736d62a6099251ab6f7e7b7/scripts/tag_rails_v1.py) · scripts/tag_rails_v1.py | [AGPL v3 文本](https://github.com/mobcat40/ComfyUI-PromptChain/blob/dcc31e4eaec61633a736d62a6099251ab6f7e7b7/LICENSE) | 局部编辑与去重思路 | shotspeak-translate |

**引用与交付。** 实际借用外部技能时，在交付说明中标明作者或组织、仓库、具体文件链接、借鉴点和本次改动。区分方法启发、直接摘录、代码改编和仅供查阅。优先固定提交，无法核实时明示。只给提示词时把出处留在随附说明或项目记录，盲评结束后再披露。不要把引用塞进生成正文。复用原文或代码前另核许可并保留所需声明。

## 两道回归题

- 版本甲有更华丽的运镜，却漏掉委托指定的关键动作。乙动作完整。先记录甲的缺项，再比较美感。若评审已看过版本说明，标为知情自评。
- 24 fps 时间线上，叠化前 4 帧、后 8 帧。后镜入点前有 6 帧，前镜出点后只有 5 帧。缺的是前镜尾部 3 帧。切点固定时可试前 4 后 5，再看动作能否接上。

个人 Harness² 的名称和灵感来自作者此前提及的 Google Research 相关工作，原始出版链接待核。镜译的五层经验与审片流程属于项目内设计，不代表上游实现或验证结果。
