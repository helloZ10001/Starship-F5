# 星舰 · 屏幕投影与定位

这些 JSON 文件可用于检查三维场景中的标注位置，也可以在标注偏移时同重新渲染的结果对照。位置和帧号跟随各自的源镜头。剪辑脚本会根据当前镜头选出对应的源帧。

| 相对路径 | 数据 |
| --- | --- |
| tracks.json | 930 条投影记录，含总装、壳体及级间定位点 |
| engineMaster/ | 210 帧的 E01 发动机部件投影及场景帧号 |
| wingMaster/ | 165 帧的 E05 翼面部件投影及场景帧号 |
| motion/T03/contacts.json | 240 帧的接触间隙、滑轨位置和标记点 |
| Projects.json | 用 Blender 回读六份工程后的场景与轨道统计 |
| Film.json | 4K 正片的编码、章节与文件校验值 |

使用 Starship_F5/Source/Showcase/compose.cjs 重新合成时，把上表中四组投影数据复制到其 --work 指向的目录，保持相对路径。仍需准备各场景的渲染帧，具体流程见 Starship_F5/Source/重新生成.md。直接剪辑时打开上级目录中的 Starship_Edit.blend 即可。

已解压主工程和剪辑包时，也可从两者的公共上级目录重新封装定稿。下面的命令生成一个新文件，保留现有影片。请先让 FFmpeg 可在命令行运行。

~~~sh
python Starship_F5/Source/Showcase/finish.py --clips Extras/Clips --audio Extras/Audio/Master.wav --out Starship_Reedit.mp4
~~~
