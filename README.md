# Starship Flight 5 · 星舰

**S30 飞船与 B12 超级重型助推器**　·　Blender 5.2　·　总装模型高 121 米

[![S30 与 B12 沿地球弧面上升的三维渲染](Gallery/flight/H01_Ascent.jpg)](Gallery/README.md)

以 SpaceX 第五次试飞构型为参考的独立三维项目。可以从一片隔热瓦的背面卡槽开始，沿着箭体查看两级的剖面，再拆开猛禽发动机，最后在发射塔观察助推器回收。部分内部结构、管线和运动时序根据公开资料推测，仅供视觉展示。

[112 张图集](Gallery/README.md)　·　[模型使用说明](Starship_F5/使用说明.md)　·　[重新生成模型](Starship_F5/Source/重新生成.md)　·　[展示片制作提示词](Extras/Showcase-Prompt-ZH.txt)

## 快速上手

| 我想做什么 | 下载或打开 | 看点 |
| --- | --- | --- |
| 直接看三维模型 | [总装查看器 · 单文件 HTML](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_3D.html) | 下载后用桌面浏览器打开，按空格分级，按 D 切换高清 |
| 看制作成果 | [4K 展示片 · 02:18](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_Showcase.mp4) | 00:18 隔热瓦分层，00:57.5 猛禽组装，02:00.5 塔臂捕获 |
| 在 Blender 中编辑 | [总工程](Starship_F5/Starship_F5.blend) · [五个工程与打印文件](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship-F5-Project.zip) | 保持目录结构，使用 Blender 5.2 打开 |
| 导入其他三维软件 | [轻量 GLB](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5.glb) · [高清 GLB](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5_HD.glb) | 两级分离、襟翼和栅格舵动画 |
| 看工程分解 | [分件拆解](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Parts_3D.html) · [横剖工具](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_Sections.html) · [A3 图册](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship_F5_Atlas.pdf) | 选取高度、核对部件编号，或导出截面图 |
| 看回收与装配 | [塔架与回收](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starbase_3D.html) · [桌面版装配](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Assembly_3D.html) | 逐帧查看捕获销，或检查等比缩小模型的配合关系 |
| 在本机运行展厅 | [独立展厅 ZIP](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/Starship-F5-Web.zip) · [使用说明](Web/README.md) | 包含三维模型、图集、影片和字幕，无需访问其他网站 |

## 获取完整作品

[下载还原脚本](https://github.com/helloZ10001/Starship-F5/releases/download/v1.0.0/download.py) · [浏览脚本](download.py) · [发行附件及校验值](Download/README.md) · [发行页](https://github.com/helloZ10001/Starship-F5/releases/tag/v1.0.0)

把 `download.py` 存到空文件夹，在该文件夹中用 Python 3.9 以上版本运行以下命令。仅使用 Python 标准库，无需登录 GitHub。

```sh
python download.py
```

脚本会下载约 3.89 GB，校验文件后在 `Full` 还原 646 个文件。保留下载缓存时请预留约 9 GB 空间。打开 **`Full/Starship_F5/打开星舰.html`** 可进入离线总目录。只要模型工程、影片、原图和离线查看器时，运行 `python download.py --only project`。

仓库的 **Code → Download ZIP** 提供源文件、Blender 工程、打印文件和预览图。原图、影片、二进制模型及独立展厅随发行版分发。

## Blender 场景

| 工程 | 内容 |
| --- | --- |
| [Starship_F5.blend](Starship_F5/Starship_F5.blend) | S30、B12、热分离环、发动机和热防护系统 |
| [Exploded_F5.blend](Starship_F5/Exploded/Exploded_F5.blend) | 动力段、发动机、襟翼、栅格舵和热分离环的拆解 |
| [Flight_F5.blend](Starship_F5/Flight/Flight_F5.blend) | 飞行、分离、滑行和再入特写 |
| [Starbase_F5.blend](Starship_F5/Starbase/Starbase_F5.blend) | 发射台、塔架、机械臂和助推器回收 |
| [Assembly_1-200.blend](Starship_F5/Desktop_1-200/Assembly_1-200.blend) | 1∶200 桌面版和插接结构 |

## 细节预览

| 一片瓦的隔热层 | 海平面型猛禽拆解 |
|:--|:--|
| ![隔热瓦和固定销](Gallery/main/29_TPS_layers.jpg) | ![动力头、管路和喷管](Gallery/studies/E01_Sea_level.jpg) |
| **33 台助推器发动机** | **塔臂与助推器回收机构** |
| ![B12 动力段](Gallery/studies/E04_Booster_bay.jpg) | ![B12 与塔臂](Gallery/pad/R01_Catch.jpg) |
| **飞船再入** | **1∶200 桌面装配** |
| ![再入效果](Gallery/flight/H12_Firefall.jpg) | ![打印分件](Gallery/kit/Exploded.jpg) |

## 在工程里查看

整箭有两个精度版本。轻量版含 2,098,809 个三角面，高清版含 10,642,549 个三角面。两版均带有分级与舵面动画。整箭、隔热瓦样件、独立分件、发射与回收共 10 个 GLB，均已通过 glTF Validator 检查。

- [651 个网格对象](Starship_F5/Parts_index.csv)按部件编号索引。使用总装查看器中的 P 编号可以定位零件。
- [18,350 片隔热瓦](Starship_F5/Tile_index.csv)按瓦片编号索引。在查看器中按 **T**，输入 12345 即可从整箭定位到一片瓦。
- [8 组拆解](Starship_F5/Exploded/说明.md)包含海平面型和真空型猛禽、飞船与助推器动力段、前后襟翼、栅格舵和热分离环。
- [桌面模型](Starship_F5/Desktop_1-200/装配指南.md)提供分件、排板和试配说明。

## 项目说明

Independent 3D study of Starship Flight 5. The geometry and sequences are illustrative. This project is not affiliated with or endorsed by SpaceX.

[来源与建模范围](Starship_F5/使用说明.md)中列出了公开参考资料。第三方组件保留各自的许可说明，包括 [Three.js](Starship_F5/Source/Viewer/THREE-LICENSE.txt)。
