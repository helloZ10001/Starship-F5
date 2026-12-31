# 星舰 F5 · 下载与校验

[播放正片](https://helloz10001.github.io/Starship-F5/#film) · [全部发行附件](https://github.com/helloZ10001/Starship-F5/releases/tag/v2.0.0) · [保存 download.py](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/download.py) · [附件校验值](SHA256SUMS.txt) · [恢复后的文件目录](Files.json)

使用 Python 3.11 或更新版本，无需额外依赖。请从发行附件保存脚本，进入脚本所在目录。先选一组即可，使用多个 --group 时会按附件名去重。

~~~sh
python download.py --list
python download.py --group film --dest Studio
python download.py --group all --dest Studio
~~~

**完整主发行版**需要下载约 4.96 GB，解压后约 5.38 GB。保留下载缓存时，请预留至少 12 GB 可用空间。脚本会验证每个附件，已有项目文件与恢复内容不一致时停止，避免覆盖修改。连接中断后重新执行相同命令，会尝试从已有进度继续下载。

| 分组 | 附件 | 下载量 | 内容 |
| --- | ---: | ---: | --- |
| film | 3 | 527.2 MB | 单文件 4K 正片和两种外置中文字幕 |
| model | 6 | 1.05 GB | 主工程、GLB、六个离线查看入口和图册，原图与影片另取 |
| edit | 3 | 822.3 MB | 主工程、十段正片、剪辑、混音和投影数据 |
| gallery | 9 | 1.43 GB | 全部 112 张原始 PNG |
| shorts | 4 | 670.2 MB | 结构巡览、装配、飞行、竖屏返场 |
| web | 1 | 705.2 MB | 可独立运行的互动展厅和本地服务器 |
| source | 1 | 246.5 MB | 五份 Blender 模型、打印文件、生成脚本和页面构建工具 |
| all | 23 | 4.96 GB | 主发行版的完整目录，共 1,051 个文件。已去除重复分发项 |

## 恢复与检查

默认下载缓存为目标目录下的 Downloads。只想取附件时加 --no-extract。将附件放在别处时，用 --cache 指向所在目录。下面的三条命令分别演示只下载、离线恢复与复查缓存。

~~~sh
python download.py --group edit --cache Packages --no-extract
python download.py --group edit --cache Packages --dest Studio --offline
python download.py --group edit --cache Packages --verify
~~~

在网页上手工下载时，把同组的 ZIP 解压到同一个空目录，保留内部目录结构。分发用的单文件、轻量包和剪辑包含有部分相同内容，按需选用。完整恢复的文件名、位置、字节数、SHA-256 和对应附件见 [Files.json](Files.json)。仓库展示的说明和缩略图为网页阅读做过调整，文件校验以发行附件中的原件为准。


## 星舰剪辑与导览

完整恢复后，打开 Studio/Starship_F5/打开星舰.html。原图、影片和模型按相对位置链接。需要剪辑时，用 Blender 5.2 打开 Studio/Extras/Starship_Edit.blend。保持 Clips 和 Audio 文件夹在它的旁边。十段 4K 画面已按章节排好，第三通道的 35 条字幕可按需开启。

单独下载 Starship-F5-Edit.zip 即可进入剪辑。若要按三维定位点重制标注，请一并使用 Starship-Tracking.zip 和 Starship-F5-Project.zip。

另有 [4K 局部原图、快门对照和短片字幕](Studies/README.md)，可在[补充发行版](https://github.com/helloZ10001/Starship-F5/releases/tag/v2.0.0-studies)单独下载。

## 发行附件索引

链接对应当前固定版本。只有原件的组成部分会列入完整组合，同内容的便携包或单文件仍可独立下载。

| 文件 | 大小 | 分组 |
| --- | ---: | --- |
| [Assembly_3D.html](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Assembly_3D.html) | 43.4 MB | 独立下载 |
| [Assembly_Preview.mp4](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Assembly_Preview.mp4) | 219.0 MB | shorts |
| [B12_Return.mp4](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/B12_Return.mp4) | 24.6 MB | shorts |
| [Flight_Preview.mp4](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Flight_Preview.mp4) | 153.7 MB | shorts |
| [Gallery-Flight.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Flight.zip) | 130.5 MB | gallery |
| [Gallery-Orthographic.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Orthographic.zip) | 44.5 MB | gallery |
| [Gallery-Parts-and-Print.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Parts-and-Print.zip) | 162.2 MB | gallery |
| [Gallery-Recovery.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Recovery.zip) | 139.1 MB | gallery |
| [Gallery-Stack-01-16.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Stack-01-16.zip) | 209.4 MB | gallery |
| [Gallery-Stack-17-32.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Stack-17-32.zip) | 199.5 MB | gallery |
| [Gallery-Stack-33-48.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Stack-33-48.zip) | 204.0 MB | gallery |
| [Gallery-Tower-Day.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Tower-Day.zip) | 176.0 MB | gallery |
| [Gallery-Tower-Return.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Gallery-Tower-Return.zip) | 167.0 MB | gallery |
| [Models-Components.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Models-Components.zip) | 116.2 MB | model |
| [Offline-Viewers.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Offline-Viewers.zip) | 195.6 MB | model |
| [Parts_3D.html](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Parts_3D.html) | 18.0 MB | 独立下载 |
| [Showcase-Audio.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Showcase-Audio.zip) | 53.1 MB | 独立下载 |
| [Starbase_3D.html](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starbase_3D.html) | 46.4 MB | 独立下载 |
| [Starship-F5-Edit.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship-F5-Edit.zip) | 575.6 MB | edit |
| [Starship-F5-Project.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship-F5-Project.zip) | 246.5 MB | model, edit, source |
| [Starship-F5-Web.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship-F5-Web.zip) | 705.2 MB | web |
| [Starship-Tracking.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship-Tracking.zip) | 257.2 KB | edit |
| [Starship.zh-CN.srt](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship.zh-CN.srt) | 2.9 KB | film |
| [Starship.zh-CN.vtt](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship.zh-CN.vtt) | 3.0 KB | film |
| [Starship_3D.html](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_3D.html) | 92.2 MB | 独立下载 |
| [Starship_F5.glb](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_F5.glb) | 59.8 MB | model |
| [Starship_F5.mp4](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_F5.mp4) | 272.9 MB | shorts |
| [Starship_F5_Atlas.pdf](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_F5_Atlas.pdf) | 51.5 MB | model |
| [Starship_F5_HD.glb](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_F5_HD.glb) | 377.9 MB | model |
| [Starship_Sections.html](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_Sections.html) | 55.7 MB | 独立下载 |
| [Starship_Showcase.mp4](https://github.com/helloZ10001/Starship-F5/releases/download/v2.0.0/Starship_Showcase.mp4) | 527.2 MB | film |

[返回作品首页](../README.md) · [独立网页展厅](https://helloz10001.github.io/Starship-F5/) · [展厅的本地运行方法](../Web/README.md)
