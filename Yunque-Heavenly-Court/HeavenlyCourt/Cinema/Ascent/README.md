# 云阙 · 朝山

**[手机播放 · 640 × 360 MP4 · 6.1 MB](yunque-r9-mobile.mp4)**　·　**[原尺寸录屏 · 1152 × 648 MP4 · 33.7 MB](yunque-r9.mp4)**

两份 MP4 都是 30 秒、24 帧/秒，带《山风与钟声》立体声。打开文件页后点击 Download raw file 下载到相册或本地播放器。无需安装 Blender 或启用 WebGL。下面的六秒无声动图节选自同一段预演。

![拾级、飞鹤与金身三段动作](yunque-r9-sample.gif)

[下载交互式五镜三维预演](五镜三维预演.html)　·　[可编辑工程 R9](云阙_朝山_R9.blend)　·　[对照九张关键帧](九帧审片.html)　·　[盲审原文](审片记录.md)

**三轮盲审均未通过电影实拍标准，已在 R9 停止。** 最后一轮认可巨佛与盘龙的尺度，主要遗留问题包括栈台连接、近景雪雾与窗光、烛火高光、香客姿态和表面反射。没有启动 1080p 成片渲染。

在 GitHub 上请点下载原始文件，或用 Git LFS 拉取文件。把 HTML 保存到本地，在支持 WebGL 2 和 DecompressionStream 的桌面版 Chrome 或 Edge 中打开。网页自带数据，不需要联网。五镜预演可暂停、拖动时间、切换镜头、慢放和微调视角。关键帧对照页保留九张原始 PNG，支持分镜和同帧并排查看。部分版本的取景和镜头焦距有变化。

在 Blender 5.3.1 打开 R9 工程，按 Shift + 左方向键回到第 1 帧，空格播放。保存时在第 192 帧，场景统计约 2,198 万个三角面。31 份图像资源已打包，回读未发现外链或缺失的资源库。工程采用 Cycles、AgX、1920 × 1080、24 帧/秒和 0.48 帧快门，未在工程内预渲染影片。

| 时间 | 帧 | 观察内容 |
| --- | --- | --- |
| 0 至 5 秒 | 1–120 | 雪路初见，二人持伞错步上阶 |
| 5 至 11 秒 | 121–264 | 入云栈，机位沿悬廊爬升 |
| 11 至 15 秒 | 265–360 | 一炷香，烛焰、薄烟与铜炉近景 |
| 15 至 22 秒 | 361–528 | 苍龙照壁，飞鹤掠过墙面 |
| 22 至 30 秒 | 529–720 | 须弥金身，提灯、长幡与归鹤 |

从 [钟山 R6](../Crest/README.md) 的独立二进制工程起步，保留历史版本。各版 Blender 5.3.1 工程均可独立打开，镜头从 1、121、265、361、529 帧开始。见[逐轮盲审记录](审片记录.md)。

[第一轮 R7](云阙_朝山_R7.blend) 包含新增的持伞人、外栈与二层石鼓。未通过实拍审查。

## 复现

请在独立副本中操作，保留 Cinema 相对目录，按 [运行环境](../技术与复现.md) 安装 Git LFS、Python 3.13、bpy 和 Blender 5.3.1。进入 HeavenlyCourt/Cinema，将待重建的朝山工程与对应轮次的 review 目录移到副本以外的空目录。生成脚本会拒绝覆盖工程，已有完整的 PNG 会跳过渲染。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
r=9
python Ascent/src/build.py "$r"
python Ascent/src/audit.py "$r"
python Ascent/src/flightcheck.py "$r"
if [ "$r" -ge 8 ]; then python Ascent/src/contact.py "$r"; fi
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Ascent/src/stills.py -- "$r"
```

图像均为 1280 × 720，Cycles 和 AgX。当前宿主可用 4 个 CPU 线程，内存上限 16 GiB，未检测到独立 GPU。脚本检测 OptiX、CUDA、HIP、oneAPI、Metal 和 CPU。审片在内存中按镜头分开上下院，保留山体和共用雾层。体积上限 72 步，反弹上限 3，金身细分 1 级，降噪使用 OpenImageDenoise。减少的几何与反弹可能影响间接光、反射及暗部细节。保存工程保留五镜和全场景。

## 工程回读

R7、R8 审片每张最多 10 采样，R9 每张最多 13 采样。五个镜头的起始姿态、焦距、景深和每帧中心与四角共 3,600 条视线写入 log。视线剔除云、烟、飞雪和飞鹤。另查 12 只鹤的翼尖等五处在可见区间内与静态网格的相交情况。射线抽查不能证明所有几何都不相交。

[第三轮 R9](log/R9.json) 在五镜中检查了 3,600 条视线，最短距离 2.007 米。对 [飞鹤](log/flight-R9.json) 做的 10,860 次轨迹检查未发现撞入静态建筑的情况。

从 R8 起可用 `python Ascent/src/contact.py 8` 逐帧检查行人。脚步站位跟随约 40 厘米深、18 厘米高的石阶。检查器沿两只鞋底各 80 个顶点向实际石阶网格投射竖直射线，逐帧记录支撑期与摆动期最小间隙。仅测量石阶表面，不包含雪泥、袍摆或帧间的整段扫掠。每一级的姿势由脚、膝、腰、披风和手中伞的位置共同决定，未使用动作捕捉。

[第二轮 R8](云阙_朝山_R8.blend) 的 [落脚检查](log/steps-R8.json) 揭示了摆动期脚尖穿阶的问题。

## 五镜实时预演

预演从实际工程逐帧取摄影机、人物、伞、提灯、烛焰、鹤群和幡面形态，按镜头裁剪、简化场景网格，保留空间深度。材质转为简化的颜色及发光参数，浏览器以 WebGL 2 绘制。日照、接触明暗、烟雪与远雾为实时近似，精细体积、反弹、景深和快门效果须在 Blender 中判断。小构件可能因简化而缺失，旋转限制在原镜头附近。网页使用原作《山风与钟声》，开始时静音，点击“开启原声”同步。播放速度受设备性能影响。

在 Cinema 目录以相同 Python 环境执行下列命令，r 指向已经下载的朝山版本，目标路径需为空。需有包含 libmp3lame 的 FFmpeg。生成工具只封装模型、动画、声音和播放器，无需先渲染逐帧图像。

```bash
tmp=$(mktemp -d)
python Ascent/view/extract.py "$r" "$tmp/world.json"
python Ascent/view/verify.py "$tmp/world.json"
python Ascent/view/assemble.py "$tmp/world.json" "$tmp/云阙.html"
# 三轮九张 PNG 均已就位后，可另行打包对照页
python Ascent/view/plates.py "$tmp/九帧审片.html"
```

[预演回读](log/viewer-R9.json) 对 26 个采样帧中的摄影机参数及 27 个动态对象进行比对。关闭细分、倒角和实体化修改器后，739,728 个顶点位置与预演解码结果的最大偏差为 0.154 毫米。此数值只反映动态网格存储精度，静态建筑按镜头简化。各镜静态几何约 66 万到 188 万个三角面。

交互网页先通过脚本模拟 WebGL 调用检查了 720 个时间位置、五次选镜和暂停播放，并在 Mesa OpenGL ES 下检查着色器编译与链接。尚未在实际浏览器中目测播放效果或测量帧率。

## 录制预演

为兼容不执行网页脚本的查看器，单独录下 R9 页面的默认运镜。录制程序读取同一份 HTML 中的网格、摄影机、动态对象、GLSL 着色器及音轨，用 Mesa OpenGL ES 3 离屏播放。按时间轴取帧，去掉网页控制条。两份 MP4 都沿用预演的简化光照和几何。此次录制没有改动工程、增加盲审轮次或启动 Cycles 成片渲染。

两份 MP4 在本机均已完整解码。各 720 帧，缩至 160 × 90 比对亮度后未发现空白或重复帧，AAC 音轨有信号。另抽查五镜各两处画面。实际色彩、光照和景深请参考九张 Cycles 原图。

在 Linux 上需有带 EGL 的 Mesa、libGL、Python 3、NumPy 以及支持 libx264 和 AAC 的 FFmpeg。先用 Git LFS 取回完整 HTML。下面的命令从 Cinema 目录运行，在副本中先将原有的三份输出移至别处，程序拒绝覆盖已有文件。

```bash
OPENBLAS_NUM_THREADS=1 python3 Ascent/view/record.py Ascent/yunque-r9.mp4
bash Ascent/view/mobile.sh
```
