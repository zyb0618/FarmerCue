# 同一场戏，换入口怎么写

[回首页](../README.md)　·　[模型适配技能](../skills/shotspeak-adapt/SKILL.md)　·　[前期调研与调度](preproduction.md)

**本页拍同一个 6 秒动作。** 女孩急停，白鞋踩出水花。男孩看见后，黄靴也踩了一下。女孩这才转头。取自[完整故事](handbook.md)中段，压成一次独立试拍。对白与音乐都省去。以下为写法示范，已核对公开资料，未用各模型做画质横评。核对日期为 2026-12-24。

## 可灵 4.5 Preview · 三种写法

[官方操作说明及 FAQ](https://kling.ai/feature/kling-4-5-preview) 的网页入口为 Video Generation → Kling 4.5 Preview → Keyframes，支持 3–45 秒。此次设置 6 秒、16:9。多镜头按顺序在正文写出切点。想一次做完 45 秒可以设置 45 秒，若难点只是两次踩水的先后，先试这 6 秒。草稿同样会消耗积分。

### A　只有文字

首尾槽都空着。需要把人物、场地、相对位置和画风写进正文。

> 傍晚细雨，水彩手绘，蓝灰天光。摄影机从店铺一侧望向公交站。画左短发女孩穿红外套、白鞋，向右跑入雨棚；画右穿黄雨靴的小男孩站在长椅旁。0–2 秒，斜侧全景，女孩收短脚步，白鞋踩进两人之间的浅水，衣摆向前荡。2–4 秒，切到男孩视线高度的双人全景。他先看白鞋，再抬黄靴，踩一下水。4–6 秒，女孩循声低头，目光从黄靴移到他脸上。只保留棚顶雨声、女孩喘息和一重一轻两声踩水。

### B　首帧已定

First frame 放双人全景，女孩在左、脚刚要落地，男孩在右。Last frame 留空。人物位置由图提供，文字从鞋落地开始。

> 从女孩悬起的白鞋接起。前两秒镜头短跟向右，鞋底压入浅水，水花扑向前方，镜头随她收住。随后男孩看向水花，黄靴抬起半拍，落在浅水右沿。最后两秒女孩才低头看黄靴，再抬眼看男孩。保持双人同框。棚顶细雨持续，第一次踩水重而散，第二次短促清脆，只留现场声。

### C　首尾帧已定

沿用 B 的首图。Last frame 放同侧双人全景，女孩已转头，两人对视，水纹尚在。先对照地砖、鞋的位置和天色，确认六秒内能从一张走到另一张。

> 白鞋向前落下，女孩在左侧收住重心，外套继续前荡。机位小幅右移后稳定，让右侧男孩一直留在原位。他看白鞋，再用一只黄靴在水坑另一侧踩出第二圈波纹。女孩先看落点，再抬眼与他对视，镜头回到尾图的双人构图。最后半秒只让水纹和衣摆继续变化。棚顶雨声不断，先重后轻两次落水声，无对白、无配乐。

**互斥情况。** 此版本网页暂不提供全能参考和中间关键帧。若必须保持首帧又想借一段视频的运镜，先观察视频的起幅、相对速度、转向和收幅，再把路径写成文字。只靠文字不能保证轨迹逐帧相同。

## 可灵 4.0 · 全能参考

[官方指南 §2](https://kling.ai/quickstart/kling-4-model-user-guide) 把 Omni Reference 与独立 Keyframes 面板分开。这里假设你有站台照片、人物设定和跟拍样片。按实际上传顺序插入素材标签，别引用不存在的素材。

> @Image1 提供站台、长椅、路沿和水坑的相对位置。@Image2 提供两人的脸型、衣色与鞋，女孩在左，男孩在右。@Video1 只参考摄影机短跟后减速的节奏。保持水彩手绘。镜头向右跟随女孩，白鞋踩进水坑左沿，机位停住。男孩盯了一眼她的鞋，模仿她踩在右沿。女孩听到第二声才转向他。只留雨声、脚步和两次不同的水响。

先要画面严格落在指定姿态时，考虑独立关键帧入口。若平台是[可灵 3.0 自定义多镜](https://kling.ai/quickstart/klingai-video-3-model-user-guide)，可将 A 的三个动作分别写入三张镜头卡，目标各 2 秒，具体按面板允许的时长调整。相同时间码在一镜到底里只表示动作节拍。

## Seedance · 多素材与精确起止

[Seedance 2.0 官方样例](https://seed.bytedance.com/zh/blog/seedance-2-0-正式发布) 展示了多素材按角色分工。按界面实际标签选择。这里还缺少动作样片，改由文字明确动作次序。

> 图片 1 只提供站台空间，图片 2 定女孩，图片 3 定男孩和黄靴。全景中女孩从左向右急停，白鞋溅起水花。男孩从右侧看向左下方。他等第一圈波纹扩开，才抬起黄靴踩入水中。女孩听到回应才转头。镜头始终在两人连线的店铺一侧。只听雨声，先重后轻的两次踩水声。

走[火山方舟 API 的 content.role](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) 时，单首帧、首尾帧、全模态参考是互斥场景。首尾帧用 `first_frame` 与 `last_frame`，参考图用 `reference_image`。若必须精确起幅，预先把两人和站台合成一张合适的首图，再走首帧路径。不要将界面的素材简称当成 API 参数。

## Veo 3.1 · 首尾之间发生什么

参照 [Google Cloud 的首尾帧工作流](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)。沿用 C 的两张图，选择支持首尾帧的入口。聚焦一次模仿，声音独立描述。

> 保持同一侧的双人全身构图。摄影机跟着左侧女孩减速，在白鞋扬起水花时停下。右侧男孩先观察，随后用黄靴重复这一下。让女孩的视线从水面抬到男孩脸上，两人终于在尾帧相视。环境声为棚顶细雨。动作声为两次错开的浅水飞溅，第二次更轻。无台词，无配乐。

## Runway · 图生视频只写变化

使用 B 的图。[官方指南](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide) 支持以自然顺序或粗略时间点提示运动。下面用一条连续运动来组织画面。

> One continuous shot. The camera tracks right with the girl and eases to a stop as her white shoe splashes into the puddle. Her jacket swings forward. The boy watches the ripples, lifts one yellow boot and taps the water. Only then does she look down at his boot and up at him.

**中文对照**　连续单镜头。摄影机跟着女孩向右移动，白鞋踩入水坑时平缓停下。她的外套向前荡。男孩看着涟漪，抬起一只黄靴，轻点水面。直到这时，女孩才低头看他的靴子，再抬眼看他。

若当前入口只输出画面，后期将两次水响分别对齐鞋底接触水面的瞬间。时间提示不保证逐帧准确。

## 如果还没有首图 · Midjourney

**文生静帧**只画急停之前的一个瞬间。

> A wide street-level view of a bus shelter in soft evening rain. On the left, a short-haired woman in a vermilion jacket leans forward, one white shoe just above a shallow puddle. A small boy in yellow rain boots watches from beside a bench on the right. Both figures visible head to toe. Fine ink contours, translucent watercolor, cool gray light and warm reflections on wet tiles.

**中文对照**　傍晚细雨，街道平视远景，公交站雨棚下，画左身穿朱红外套的短发女子身体前倾，一只白鞋悬在浅水上方。画右穿黄雨靴的小男孩站在长椅旁看着她。两人从头到脚都在画内。纤细墨线、透明水彩，冷灰天光与湿地砖上的温暖倒影。

| 你手上的素材 | 放到哪里 | 文字应该补什么 |
| --- | --- | --- |
| 一张想借构图的街景 | [Use for inspiration](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images) | 描述完整成图，重点写人物在站台的相对位置 |
| 只喜欢一张画的纸纹和颜色 | [Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference) | 写内容与动作瞬间，不指望风格参考锁住人脸 |
| 想保留原站台并换入人物 | [V8.X / V9 Edit with prompt](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model) | “保留第一张的道路和长椅，把第二张的女孩放在水坑左侧，白鞋刚要落地。” |

[官方长度说明](https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics) 记录 V8.X 超过 1024 字符会自动缩写改述，V9 对应阈值为 4096 字符。按所选版本核对。中英文是两份对照，实际提交选一份。控制参数按使用入口另设。
