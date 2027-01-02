# 用分镜定位成片里的可疑片段

从仓库根目录运行。道具检查只需 Python 3.9+，视频审片还需本机 PATH 中的 ffmpeg、ffprobe。工具只读取本地文件，审片页保留分镜文字和文件名，不嵌入视频。对外分享前先确认这部分内容可以公开。

## 先试一盏灯 · Try the prop check without FFmpeg

渡客在第 02 镜把灯笼交到左手，第 03 镜却又提在右手。[示例表格](lantern.csv)故意打乱了行序。

```sh
python tools/continuity.py examples/review/lantern.csv
```

应看到 `镜02→03 渡客 灯笼 手 左→右`，退出码为 1。把第 03 镜的「右」改成「左」再跑，结果应为「未发现变化」，退出码为 0。

Run the command with Python 3.9+ from the repository root. The lantern moves to the left hand in shot 02 as planned. The switch back to the right in shot 03 is flagged (exit 1). Change `右` to `左` in the row marked `03` and rerun for a clean result (exit 0).

## Quick start · 第一次跑通

From the repository root, run the two commands below with Python 3.9+ and FFmpeg (including ffprobe and libx264). Use a directory without an existing `cut.mp4` or `review.html`. Open `review.html` locally and select `cut.mp4`. In row **2.2**, click **黑场 5.00s** to seek to the black tail. No account or video upload is needed. The report includes script text and file names.

两段示例各 3 秒。可用自己的成片替换 cut.mp4。想先测试检测结果，可用下面的命令生成 6 秒、无音轨的测试素材，最后一秒是静止的黑场。

```sh
ffmpeg -n -v error -f lavfi -i "testsrc2=size=640x360:rate=24:duration=5" -vf "tpad=stop_duration=1:stop_mode=add:color=black" -c:v libx264 -pix_fmt yuv420p cut.mp4
python tools/reviewcut.py cut.mp4 examples/review/A.txt examples/review/B.txt --aspect 16:9 --audio none --output review.html
```

用浏览器打开 review.html，选中刚才的成片，点击第二段第二镜的黑场时间。它应当定位到全片约第 5 秒。页面用输入顺序和分镜计划推算切点，无法识别实际剪辑偏移。可变帧率视频以平均帧率近似，精确到帧的审查请先使用恒定帧率素材。

### 结果对照 · Expected output

| 片段与镜号 / Clip.shot | 起点 / Start | 待复核 / Review |
| --- | ---: | --- |
| 1.1 | 0.00 s | — |
| 1.2 | 1.50 s | — |
| 2.1 | 3.00 s | — |
| 2.2 | 5.00 s | 黑场 / Black · 停帧 / Freeze |

黑场阈值 0.1 秒，停帧和静音各 0.5 秒。只检查选中的视频轨和首条音轨。闪白、刻意停顿和留白等艺术判断需要人工复核。静音指信号较弱，不能据此判断是否有背景音乐。音轨策略 none 要求完全没有音轨。音轨策略 required 仅看是否存在音轨。

## 对照前后两镜的道具

示例故意把第二段的缆绳记成左手。沿用上面的测试片，运行

```sh
python tools/reviewcut.py cut.mp4 examples/review/A.txt examples/review/B.txt --ledger examples/review/A.csv --ledger examples/review/B.csv --output props.html
```

打开 `props.html`，选入视频。在第 2.1 镜点击 **1.2 尾帧** 与 **2.1 首帧**，对照第 3 秒切点两侧。提示来自 CSV，测试片只演示定位，实际画面要自己看。把 B.csv 的「左」改为「右」，或在已安排换手时把主动变化填为「手」，用新文件名重跑，提示就会消失。

每段脚本按顺序配一份 `--ledger`。镜号按段从 1 开始，可写 01，可跳过没有记录的镜头。工具按镜号排序，分别追溯手和数量上次有记录的镜头。变化只提示复核，不改变审片命令的退出码。分享页面前也要检查人物和道具信息。

## 分开使用

```sh
python tools/cutcheck.py cut.mp4 --seconds 6 --aspect 16:9 --scan
python tools/shotmarkers.py examples/review/A.txt examples/review/B.txt --fps 24 --format ffmetadata
python tools/continuity.py examples/review/A.csv examples/review/B.csv --json
```

- 规格或道具检查返回 0 表示通过，1 表示需要修正，2 表示输入或执行错误。审片页即便规格不符也会生成，不覆盖已有文件。黑场、停帧和静音只提示复核。
- 分镜按段从 0 秒开始，一行一个时间段。输出取左闭右开帧区间。章节结果可作为 FFmpeg 的 ffmetadata 输入。
- 道具检查的 CSV 表头和样例见 `python tools/continuity.py --help`。连续片段可重用镜号。变化列填「手」只重置左右手判断，仍会核对数量。独立场景另起一次命令。
- 单独检查 CSV 时，每个文件的镜号全为数字就按数值排序，含文字则保留行序。同一人物的同一道具不能在同一镜重复登记，`01` 和 `1` 视为同一镜。
