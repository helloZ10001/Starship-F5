# 独立网页播放器

> [在线展厅](https://helloz10001.github.io/Starship-F5/) · [分组下载与校验](../Download/README.md) · [全部发行附件](https://github.com/helloZ10001/Starship-F5/releases/tag/v2.0.0)
>
> 网页版的图片链接使用预览图。原图、视频与配套媒体按目录保存在发行附件中。以下本地路径适用于恢复后的工程。

以发行包中的 Web/site 为输入，生成可放在子目录中的静态作品页。在项目根目录执行。请使用 Python 3.11 及以上版本，预先将 FFmpeg、FFprobe 加入 PATH。输出位置请使用新的空目录。

~~~sh
python Pages/build.py ../Exhibition
~~~

启动任意支持 HTTP Range 的本地静态服务器，以输出目录为根目录进行检查。部署时保留 .nojekyll、ultra、字幕和索引文件的相对位置。4K 流使用 HLS 分段传输，页面也保留较低清晰度的 MP4 路径。在片库中点选章节，可直接跳到对应镜头。分段与原始 4K 文件使用同一时间轴。

hls.light.min.js 是随作品分发的 hls.js 浏览器构建，授权条款保存在 [HLS-LICENSE.txt](HLS-LICENSE.txt)。仓库的 gh-pages 分支包含可直接托管的静态成品。
