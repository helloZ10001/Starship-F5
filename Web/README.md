# 星舰 F5 · 独立互动展厅

> [在线展厅](https://helloz10001.github.io/Starship-F5/) · [分组下载与校验](../Download/README.md) · [全部发行附件](https://github.com/helloZ10001/Starship-F5/releases/tag/v2.0.0)
>
> 网页版的图片链接使用预览图。原图、视频与配套媒体按目录保存在发行附件中。以下本地路径适用于恢复后的工程。

先解压，再从本目录启动本地服务。使用 Python 3.10 或更高版本。

~~~sh
python serve.py
~~~

打开终端显示的本机地址，按 Ctrl + C 停止。也可以指定端口，例如 **python serve.py 8178**。服务仅监听本机。浏览器需要启用 JavaScript 和 WebGL 2。影片、章节、字幕、模型、材质与图片均由 site 目录提供。不要用文件管理器直接双击网页。

如要自托管，请把 site 的内容整体放入同一目录，保持子目录不变，并允许 HTTP Range 请求。

## 影片和模型

在放映室观看 2 分钟的展示片，按章节跳到对应零件。另有 70 秒结构巡览和 8 秒竖屏返场。装配、横剖、零件拆解、发射场与图库均可交互。

## 重新生成

使用完整发行包，保持 Web 与 Starship_F5 同级。安装带 libx264 的 FFmpeg、ffprobe 和 Node.js 24 后，在 Web 目录依次执行以下命令。

~~~sh
npm ci
npm run build
npm run check
npm start
~~~

构建脚本从上一级的 Starship_F5 读取建模资产和影片，输出到 Web/output/starship。可以用 STARSHIP_ROOT 指定建模根目录。源代码下的 preview 服务使用构建结果。serve.py 使用本目录内随包提供的 site。
