# 发行文件指南

[下载页](https://github.com/helloZ10001/Starship-F5/releases/tag/v1.0.0) · [下载脚本](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/download.py) · [SHA-256 清单](SHA256SUMS.txt)

## 自动还原

先将 `download.py` 存到可写入的目录，终端进入同一目录。需要 Python 3.9 或更新版本。脚本在下载和还原时校验每个文件，遇到已有且内容不同的文件会停止，保留现有内容。网络中断后可重复运行。服务器支持分段下载时会尝试从中断位置继续。

| 命令 | 结果 |
| --- | --- |
| `python download.py` | 完整工程、展厅、独立片头、三个原始音轨与通用提示词，共 646 个文件 |
| `python download.py --only project` | 还原 `Full/Starship_F5` 的 333 个文件 |
| `python download.py --only web` | 还原单独运行的展厅和构建源码，共 308 个文件 |
| `python download.py --only extras` | 还原 `Full/Extras` 的 5 个文件 |
| `python download.py --list` | 仅列出 22 个必需的发行附件及大小 |
| `python download.py --verify` | 不联网，校验还原后的文件 |
| `python download.py --cache ./assets --offline` | 从自行下载到 `assets` 的附件还原，不联网 |

默认的下载缓存为脚本旁的 `Starship-Downloads`，可用 `--cache` 指定其他位置。输出目录默认为脚本旁的 `Full`，可用 `--output` 指定。选择单个部分时，校验也需带上同一 `--only` 选项。

## 按需手动下载

下面的 ZIP 文件都可以独立解压。用同一个空目录作为解压位置，可得到统一的 `Starship_F5` 文件夹。使用离线目录时，请将各部分放回原位。

| 文件 | 用途 |
| --- | --- |
| [Starship-F5-Project.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship-F5-Project.zip) | 5 个 Blender 工程、源码、索引、说明、14 个 STL 与 5 个 3MF |
| [Offline-Viewers.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Offline-Viewers.zip) | 离线目录、总装、横剖、分件、发射场和桌面版查看器 |
| [Models-Components.zip](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Models-Components.zip) | 8 个独立 GLB，包括 S30、B12、热分离环、纵剖、猛禽对照和回收动画 |
| [整箭图 01–16](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Stack-01-16.zip) · [17–32](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Stack-17-32.zip) · [33–48](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Stack-33-48.zip) | 48 张原尺寸渲染 |
| [飞行](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Flight.zip) · [正交](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Orthographic.zip) · [零件与打印](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Parts-and-Print.zip) | 12 张飞行、11 张正交、8 张拆解、9 张打印装配图 |
| [发射台](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Tower-Day.zip) · [塔架与返场](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Tower-Return.zip) · [回收](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Gallery-Recovery.zip) | 24 张发射场原图 |

以下六个文件可直接单独使用。手动还原完整工程时，从 `Starship_F5` 目录开始，按表内路径存放。

| 文件 | 路径 |
| --- | --- |
| [4K 展示片](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_Showcase.mp4) | `Starship_Showcase.mp4` |
| [4K 结构巡览](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5.mp4) | `Starship_F5.mp4` |
| [回收慢看](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/B12_Return.mp4) | `Starbase/B12_Return.mp4` |
| [轻量整箭](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5.glb) | `Starship_F5.glb` |
| [高清整箭](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5_HD.glb) | `Starship_F5_HD.glb` |
| [A3 比例图册](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5_Atlas.pdf) | `output/pdf/Starship_F5_Atlas.pdf` |

还原后，在 `Starship_F5` 目录中运行 `python -B Source/verify_files.py` 可比对 332 个文件和随工程提供的校验清单。这个清单针对完整发行版。仓库中的中文指南把大文件链接改成了 GitHub 下载地址，方便在线阅读。

## 展厅与其他素材

[独立展厅](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship-F5-Web.zip) 附带可直接运行的静态文件和只在本机监听的 Node.js 预览服务。请看 [启动说明](../Web/README.md)。

[18 秒片头](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5_Intro.mp4) · [交互、机械与配乐音轨](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Showcase-Audio.zip) · [通用展示片提示词](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Showcase-Prompt-ZH.txt)

发行页中另列出了五个可以直接下载的独立 HTML 查看器。它们也包含在 `Offline-Viewers.zip` 中，自动还原时只需下载一次。
