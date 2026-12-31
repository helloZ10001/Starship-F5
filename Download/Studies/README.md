# 星舰 F5 · 局部原图、快门对照与短片字幕

[补充发行版](https://github.com/helloZ10001/Starship-F5/releases/tag/v2.0.0-studies) · [正片放映](https://helloz10001.github.io/Starship-F5/#film) · [发行附件校验值](SHA256SUMS.txt) · [文件索引](StudyFiles.json)

## 结构巡览的两个局部片段

[55 张 4K 原始画面 · 461 MB](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0-studies/F5_4K_Plates.zip) · [70 秒影片](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_F5.mp4)

这些原图对应 70 秒、每秒 30 帧的结构巡览。影片总计 2,100 帧，以下仅收录留存的两个局部。PNG 保留原始压缩像素数据，已清除设备与路径元数据。

| 目录 | 内容 | 影片帧号 | 原图 |
| --- | --- | --- | ---: |
| Tiles | 隔热瓦背部卡位 | 772 和 780 | 2 张 |
| Ring | 热分离环 | 1337 至 1392 范围内的留存帧 | 53 张 |

帧号从 1 开始。对应秒数等于帧号减 1 后除以 30。跳过的编号没有用邻帧补齐。可在 [CSV 索引](Frames.csv) 中按画面时间查找。

## 同机位快门对照

[下载六组 4K 成对画面 · 101 MB](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0-studies/F5_Shutter_Comparison.zip)

取景帧为 76、526、743、1133、1546 和 1868。打开 Crisp 与 Blur 目录内的同名图像，观察镜头运动在网格舵、隔热瓦和轮廓上的变化。这 12 张图为测试渲染，与上述 55 张原图分开保存。

## 三部短片的中文字幕

[全部字幕打包下载](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0-studies/F5_Short_Films_Subtitles.zip)。字幕从各短片自带的字幕轨导出，保留原始时间码。

| 影片 | 时长 | SRT | WebVTT |
| --- | --- | --- | --- |
| [结构巡览](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_F5.mp4) | 01:10 | [SRT](Captions/Starship_F5.zh-CN.srt) | [VTT](Captions/Starship_F5.zh-CN.vtt) |
| [装配预览](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Assembly_Preview.mp4) | 01:00 | [SRT](Captions/Assembly_Preview.zh-CN.srt) | [VTT](Captions/Assembly_Preview.zh-CN.vtt) |
| [飞行预览](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Flight_Preview.mp4) | 00:30 | [SRT](Captions/Flight_Preview.zh-CN.srt) | [VTT](Captions/Flight_Preview.zh-CN.vtt) |

## 校验与使用

每个 ZIP 均可单独解压。SHA256SUMS.txt 对应本页列出的附件，StudyFiles.json 列出每个归档内的文件、长度和校验值。主发行版的 download.py 只下载主发行版文件。这里的内容可按需另取。
