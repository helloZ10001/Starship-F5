# 星舰 · 剪辑工程

> [在线展厅](https://helloz10001.github.io/Starship-F5/) · [分组下载与校验](../Download/README.md) · [全部发行附件](https://github.com/helloZ10001/Starship-F5/releases/tag/v2.0.0)
>
> 网页版的图片链接使用预览图。原图、视频与配套媒体按目录保存在发行附件中。以下本地路径适用于恢复后的工程。

用 Blender 5.2 打开 Starship_Edit.blend。保持 Clips 和 Audio 文件夹与工程同级。

- 画面为 3,840 × 2,160，30 fps。10 个章节含原片的动态技术标注，均可单独使用。
- 通道 1 是已对齐的最终混音，通道 2 是画面。通道 3 的 35 条中文字幕默认关闭，开启后可烧录进导出画面。
- Audio/Master.wav 是将定稿音轨解码为 48 kHz、24 位立体声的剪辑用副本。Score.wav 和 Mechanisms.wav 是重混用的原始录音。它们的起点及增益由混音脚本确定。
- 可用 Starship_F5/Source/Showcase 中的 mix.py 重新混音，用 finish.py 组合章节并附加可关闭的中文字幕。完整流程见建模目录 Source/重新生成.md。
