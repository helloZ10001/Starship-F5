# 星舰 F5 · 独立交互展厅

可在浏览器中旋转和拆开星舰、沿高度查看剖面、放大 112 张图、跟随影片跳转到对应的三维部件。模型、图片、字幕和影片都从本机读取。

## 直接观看

下载发行页中的 **Starship-F5-Web.zip**，解压并进入 `Web` 文件夹。在已安装 Node.js 24 的电脑上执行

```sh
node scripts/starship/preview.mjs
```

然后打开 [本机展厅](http://127.0.0.1:4327/cinema/starship/)。按 Ctrl+C 可以停止服务。浏览器需要 WebGL 2 和 H.264 支持。直接观看无需安装 npm 依赖。服务只在本机回环地址上监听，只返回清单里的文件。

| 入口 | 操作 |
| --- | --- |
| [放映室](http://127.0.0.1:4327/cinema/starship/#film) | 选择 720p、1080p 或 2160p。第 18 秒进入隔热瓦特写，第 57.5 秒开始拆解猛禽。 |
| [总装](http://127.0.0.1:4327/cinema/starship/#model) | 切换整箭、飞船、助推器和局部分件，旋转并拖动分解滑杆。 |
| [图集](http://127.0.0.1:4327/cinema/starship/#gallery) | 按主题查看大图、放大并拖动。 |

## 从源码重新生成

仓库中的 `Web` 保存构建脚本。先用项目根目录的 `python download.py` 还原完整模型，再将 `STARSHIP_ROOT` 指到解压后的 `Starship_F5`。从源码构建需 Node.js 24、npm 和含 libx264 的 FFmpeg。下面是从仓库根目录开始的 PowerShell 示例。

```powershell
$env:STARSHIP_ROOT = (Resolve-Path -LiteralPath ./Full/Starship_F5).Path
Set-Location Web
npm ci
npm run build
npm run check
npm start
```

使用发行包还原全部内容时，若 `Web` 与 `Starship_F5` 同级，可省略 `STARSHIP_ROOT`。如果 FFmpeg 未加入 PATH，请把 `FFMPEG` 设置为可执行文件的绝对路径。

发布目录为 `output/starship/site`，清单在 `output/starship/release.json`。对外部署时，只提供清单中的静态文件。保持目录结构，启用多媒体和二进制文件的 HTTP Range 请求。第三方组件使用其各自的许可，Three.js 的许可文本随构建输出提供。
