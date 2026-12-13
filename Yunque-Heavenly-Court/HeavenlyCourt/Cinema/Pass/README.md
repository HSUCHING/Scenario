# 云阙 · 照雪

**[30 秒手机 MP4 · 6.5 MB](yunque-r12-mobile.mp4)**　·　[30 秒预演 MP4 · 18.8 MB](yunque-r12.mp4)　·　[可编辑工程 R12](云阙_照雪_R12.blend)　·　[交互式五镜预演](五镜三维预演.html)　·　[盲审原文](审片记录.md)　·　[原图对照](关键帧.md)

下方是预演的几段无声节选。两份 MP4 都使用同一段 24 帧/秒的三维动作和《山风与钟声》立体声音轨。GitHub 文件页如只显示文件信息，可点击 Download raw file 下载后在本地播放。

![六秒动作节选](yunque-r12-sample.gif)

**电影实拍质感未通过第三轮盲审。** 上述预演用于观察人物、建筑遮挡与运镜，保留简化几何。画面质感请看下方两张 Cycles 审片原图与[完整七张原图](关键帧.md)。没有启动最终 1080p 电影渲染。

![香案近景](review/R12/F0314.png)
![佛国](review/R12/F0621.png)


本阶段承接[朝山 R9](../Ascent/README.md)，从已核验的独立二进制工程继续制作。保留朝山、钟山与霁光的源文件。本阶段[逐轮的改动和匿名盲审原文](审片记录.md)与审片 PNG 一起保存。

## 复现环境

主机拥有 4 个可用 CPU 线程、16 GiB 内存配额，没有独立显卡。本地使用 Blender 5.3.1、Cycles、AgX，在 [Cinema 的 Python 环境](../技术与复现.md) 中运行。每次运行都从 SHA256 值为 `235d4d714bea076d17139c2f9ea117f63494e9ecdb52de8f38c20ef4652d30b5` 的朝山 R9 起步，累积应用所选版本之前及当前的脚本。需要保留历史仓库目录和 Git LFS 实体文件。按以下步骤操作独立副本，在 HeavenlyCourt/Cinema 目录运行。将要重建的同名工程与对应 review 子目录移至副本外，脚本拒绝覆盖已有工程，遇到尺寸、首尾标识正确的审片 PNG 会跳过。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
r=12
python Pass/src/build.py "$r"
python Pass/src/audit.py "$r"
python Pass/src/flightcheck.py "$r"
python Pass/src/contact.py "$r"
python Pass/src/snowcheck.py "$r"
if [ "$r" -ge 11 ]; then python Pass/src/gesture.py "$r"; fi
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Pass/src/stills.py -- "$r"
```

从 R12 开始，重建经案需要 Linux 系统的 `fonts-noto-cjk` 及其 Noto Serif CJK Regular 字体集合，在 `/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc` 读取。字体采用 SIL Open Font License 1.1。工程里经文已转成网格，打开已有工程无需安装该字体。R10 和 R11 如需单独重建，改用相应的 r 值即可。

## 画面与限制

工程为 1920 × 1080、24 帧/秒，1 至 720 帧，五镜从第 1、121、265、361、529 帧切换。按 Shift + 左方向键回开头，空格播放。快门时间调至 0.301 帧，减少上升运动中的拖影。

审片脚本依次检测 OptiX、CUDA、HIP、oneAPI、Metal 和 CPU。本机实际为 CPU。审片分辨率为 1280 × 720，最多 14 个采样、3 次反弹、72 步体积采样，启用 OIDN。为限制内存，审片时在内存中按镜头隐藏另一处院落，保留共用环境和雾层，金身细分限制为一级。朝山的审片脚本曾在雪寺镜头保留上院光轮，产生悬空圆环。本阶段让它和金身一起参与可见性切换。工程保存时两处院落均保留。远方遮挡、微小材质、间接光和反射可能与完整场景有差异。

工程检查包含全部镜头中心和四角的 3,600 条视线，跳过烟、云、雪和飞鹤。飞鹤检查跟踪每只鹤的五个顶点与静态建筑间的相交情况。脚步检查在前 264 帧中逐帧从鞋底采样至石阶。均为抽样测试，无法涵盖所有布料、帧间扫掠、积雪和物体碰撞。检查结果保存在 log。

碎雪检查对每个雪团的中心线底点沿竖直方向测量至下方原始地表的距离，取残雪和驳岸两者较高处作为接触面。此检查不覆盖整团的外侧轮廓。

## 五镜预演与播放

桌面 Chrome 或 Edge 支持 WebGL 2 和流解压时，可以下载 HTML 离线交互。点击“开启原声”同步声音，空格暂停，鼠标拖动可在取景范围内微调角度。执行环境做了离屏图形回放与视频解码检查，浏览器性能因设备而异。手机优先下载小版 MP4。

在上述 Python 环境和 Linux Mesa EGL、libGL、FFmpeg 下，在独立副本中移开同名的 HTML 和预演影片。复现本阶段唯一一次五镜预演录制可运行以下命令。

```bash
tmp=$(mktemp -d)
python Pass/view/extract.py 12 "$tmp/world.json"
python Pass/view/verify.py "$tmp/world.json"
python Pass/view/assemble.py "$tmp/world.json" Pass/五镜三维预演.html
python Pass/view/record.py Pass/yunque-r12.mp4
bash Pass/view/mobile.sh 12
python Pass/view/check_video.py 12
```

提取器复用朝山版的帧采样算法，逐帧读取模型、变形与摄影机。在可见区间内提取两组行人、三位礼佛者、伞、提灯、火焰、鹤与幡。按镜头视野裁剪静态网格，移除部分小倒角。预演用实时着色近似简化材质、雾、照明、烟雪和接触阴影，不能反映 Cycles 的间接光、动态模糊、景深或最终材质。录制程序从 HTML 取出数据和 GLSL，按默认运镜离屏播放 896 × 504 画面，再编码 H.264 视频和 AAC 立体声。640 × 360 版和动图由同一份录屏转码。

[工程回读](log/R12.json) 记录的第 192 帧有 23,330,783 个三角面、31 张内嵌图像，无外部资源或链接库。[动作比对](log/viewer-R12.json) 抽取 26 帧、30 个动态对象共 1,012,828 个顶点位置，在关闭倒角、实体化与细分修改器后测得最大偏差为 0.154 毫米。这只反映动态网格的传输精度。可参考[礼佛动作测量](log/gesture-R12.json)、[飞行检查](log/flight-R12.json)、[鞋底检查](log/steps-R12.json)与[碎雪检查](log/snow-R12.json)。

两份 MP4 已完整解码并检查各帧亮度和音频，结果见[录屏验证](log/playback-R12.json)。每份各 720 帧，先将亮度缩小至 160 × 90 便于逐帧比对，没有检测到重复或全黑画面。播放器的五个选镜按钮和 720 个时间位置通过模拟调用检查，未在真实浏览器或手机中实测播放。

录屏中经页的墨线和下层纸张在缩小后局部重叠，天宫地坪有大块明暗分界，材质与 Cycles 原图存在明显差异。请用录屏检查动作，使用对应的审片 PNG 观察照明和表面。
