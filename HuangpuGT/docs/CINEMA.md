# 从首版画面核对本轮改动

> 本页记录[上一版 23 镜头影片](https://github.com/HSUCHING/Scenario/tree/3ef50cda28c7922fd031d31659e4c507c6e2f006/HuangpuGT)。当前分支的录制方式和片尾镜头见[冬夜流光](WINTER.md)。

基准为《制作上海地标写实赛车游戏影片》交付的 [c823564](https://github.com/HSUCHING/Scenario/commit/c823564) 工程、[交付时福州路画面](images/look6.41.jpg)、[30 秒逐秒预览](images/MP4.jpg) 及 [1,800 帧相机表](../film/frames/views.csv)。首版使用 Apple M2 Max、Metal、Forward+，30 秒影片为 2560 × 1440、60 fps。首版 Cycles 静帧单独记录在[路径追踪预览](images/paths.jpg)。

## 同机位看差异

点击图片可查看 2560 × 1440 原尺寸。两栏用同一台 Linux 云端机器的 Godot 4.7.2、Vulkan Forward+、4× MSAA 和 FXAA 重渲。首版取自归档代码，未调用本地 Mac 或读取原始 MP4。两版按同一个首版时间步执行 `film_frame`。程序逐帧比对归档中的车身中心、相机位置、镜头朝向与视角。晴天太阳方向、强度、环境光及曝光按首版校准。新版车辆另有冷色补光，驾驶员有座舱反射光。没有对输出图做后期补绘。

| 首版云端复渲 | 新版云端实渲 |
| --- | --- |
| [![福州路首版](images/Cinema/First0385.jpg)](images/Cinema/First0385.jpg) | [![福州路新版](images/Cinema/Now0385.jpg)](images/Cinema/Now0385.jpg) |
| [![外滩首版](images/Cinema/First0493.jpg)](images/Cinema/First0493.jpg) | [![外滩新版](images/Cinema/Now0493.jpg)](images/Cinema/Now0493.jpg) |
| [![车头首版](images/Cinema/First0060.jpg)](images/Cinema/First0060.jpg) | [![车头新版](images/Cinema/Now0060.jpg)](images/Cinema/Now0060.jpg) |
| [![驾驶席首版](images/Cinema/First0682.jpg)](images/Cinema/First0682.jpg) | [![驾驶席新版](images/Cinema/Now0682.jpg)](images/Cinema/Now0682.jpg) |

- **385 帧，6.417 秒**。同一斑马线上的轮圈、车门反光、沿江绿篱和楼面窗格。第一次复查发现环球金融中心只剩轮廓。原 GLB 正反两面使用了相同的顶点顺序，新着色器恢复双面显示后重拍本帧，梯形开口与塔身均可见。
- **493 帧，8.217 秒**。新汇丰大楼的拱门、门扇、石块接缝与柱头细节更清楚。钟面受到前楼檐口遮挡，需结合正面镜头判断。外滩树木在重建立面时有重新布置。
- **60 帧，1 秒**。车漆暗部更亮，反光更窄。A 柱仍遮挡了部分驾驶员。原车身曲面与轮毂几何保留。
- **682 帧，11.367 秒**。核对驾驶席的手套、仪表与路面可见性。车内相机隐藏头部及躯干，手臂独立保留。

第 60、493、682 帧来自本轮双面材质修正前的同一次对照测试。第 385 帧另行复拍。以上画面用于检查材质、建模与取景。全片的镜头连贯性、雨夜和反射更新需要在连续图像与最终编码后另行判断。

[机位、帧号及图片校验值](verification/cinema-frames.json)记录了四组对照与两分钟演示的四个关键帧。

运行 `python3 source/compare.py`，生成自带图片、可离线拖动分隔线的 `build/HuangpuGT_Comparisons.html`。

## 两分钟成片验收

![成片解码预览，清晨、前轮、外滩、高架、蓝调时刻和陆家嘴夜景](images/Cinema/Master.jpg)

2026 年 12 月 14 日，云端完成 `HuangpuGT_Master_1440p60.mp4`。共 23 个镜头、7,200 帧，画面和声音均为 120 秒。H.264 画面为 2560 × 1440、60 fps、BT.709。AAC 双声道音轨为 48 kHz，只使用车辆及环境声。文件实测 788,048,989 字节，符合 800 MB 上限。

[整片解码及校验记录](verification/cinema-master.json)包含文件 SHA-256、两遍编码参数和每个镜头的压缩差异。解码画面对照剪辑后的输入，平均 SSIM 为 0.9763。前轮段的 240 帧与补拍试片使用相同的源帧摘要。另从成片抽查第 299、300、539 和 540 帧，确认整车、左前轮和滨江远景的两个切点。游戏内 F8 回放和早期 720p24 Release 仍保留原镜头。

## 两分钟演示的关键帧

| 左前轮 · 5 秒 | 海关与汇丰 · 37.5 秒 |
| --- | --- |
| [![低机位跟拍](images/Cinema/FrontWheel.jpg)](images/Cinema/FrontWheel.jpg) | [![钟楼](images/Cinema/Frontage.jpg)](images/Cinema/Frontage.jpg) |
| [![高架](images/Cinema/Elevated.jpg)](images/Cinema/Elevated.jpg) | [![外滩夜行](images/Cinema/Night.jpg)](images/Cinema/Night.jpg) |
| 延安高架 · 42.5 秒 | 外滩 · 107.5 秒 |

地图数据 © OpenStreetMap contributors，采用 [ODbL 1.0](https://www.openstreetmap.org/copyright)。桥下的铺装、树池、灯和路缘均为程序生成，桥面高程与匝道仍有简化，详见[地图精度](ROUTE.md)。

[录制场景](../cloud/master.gd) 采样 [Tour.gd](../game/Tour.gd) 的昼夜与 23 个分镜。第 8 个镜头拍摄立面全景，关闭景深。驾驶员眼球减弱了反射，发际线加入不规则的短发。沿江树池加入分块实例化的叶片。车漆调整金属度与清漆粗糙度，路面和影子由场景实时计算。

游戏与所有新录制入口只使用[车辆及环境音](MUSIC.md)。历史发布文件没有改动。

### 第 2 个镜头改为前轮跟拍

1440p60 正片在第 5 秒切到左前轮，沿翼子板移向侧面，第 9 秒切回滨江远景。第 299 帧和第 540 帧都保留。第 300 至 539 帧全部使用[新机位](../cloud/rolling.gd)独立拍摄，焦点落在轮圈和翼子板上。位置、朝向、转速、光照时刻、车速和路况均依照原始时间线。全片仍为 120 秒，原始车辆与环境音轨没有剪接。其他镜头中的驾驶员、游戏内 F8 回放和历史 720p24 视频不变。

[剪辑脚本](../source/rolling.py)单独保存补拍帧，按场景和机位脚本的摘要区分不同版本。原素材保留在录制目录。合成时先核对补拍画面的时间、车速、座舱状态、雨量和分镜编号，再检查新旧镜头没有共用任何帧。缺帧或时间线不符时停止编码。两遍编码与解码后比对使用同一组剪辑后的原始图像。验收报告的 `shot_2` 字段记录替换区间和摘要。

[6 秒试片的解码画面](images/Cinema/WheelCuts.jpg)与[校验记录](verification/cinema-wheel.json)覆盖第 4 至第 10 秒。首尾各保留一秒原镜头，中间 240 帧与旧特写没有任何相同的帧。360 帧解码检查通过，前轮段平均 SSIM 为 0.9924。试片单独加了半秒淡入，主片只在片头淡入。音轨为该时段的引擎和环境声。该段数据只对应试片。正式编码结果见[整片记录](verification/cinema-master.json)。

## 两分钟成片的 800 MB 上限

[编码入口](../source/tour_film.py) 对 1440p60 正片按 **800,000,000 字节**检查整个 MP4，包括画面、音频、索引和元数据。先保留 1% 的空间，再扣掉每秒 256,000 比特的 AAC 音频，向下取整得到 52.5 Mbps 的平均视频码率。两条流合计预计约 791.34 MB。实际文件大小以编码结束后读取的字节数为准。

H.264 使用 libx264 的 slow 预设和两遍编码。第一遍分析镜头复杂度，第二遍在总预算内分配码率。两遍都从同一组原生帧读取。遇到超限时按实测大小调低目标码率并重跑，最多三次。每次重新读取原始帧和无配乐 PCM，保持 2560 × 1440、60 Hz、7,200 帧和 120 秒。若三次均超限，程序保留源帧并报错，已有成片不会被替换。

正式文件只在大小及音画检查通过后生成，验收记录与成片分开保存。

- 编码脚本检查文件字节数，ffprobe 检查分辨率、帧数、时长、色彩和 48 kHz 立体声音轨。
- FFmpeg 再次解码音画，逐帧与经过同一色彩转换、淡入淡出和地图署名处理的原始画面比较。缺帧或统计异常会中止。
- `review/master60/<版本指纹>/verified.json` 记录成片摘要、每次编码的大小，以及全片和每个镜头的平均 SSIM、最低 SSIM 与对应帧号。SSIM 衡量编码前后的画面差异，主体造型、镜头设计和反射连续性仍须单独检查。

### 试压结果

用第 720 至 839 帧的同一段外滩横向跟车画面比较。两个样本各 120 帧，使用相同的半秒淡入和车辆环境原声。表内测量对照各自编码前的画面。[参数、摘要和实测记录](verification/cinema-size.json)

| 编码设置 | 两秒 MP4 大小 | 平均 SSIM | 亮度 PSNR |
|---|---:|---:|---:|
| 原 H.264 medium，CRF 14 | 17.49 MB | 0.9876 | 43.50 dB |
| H.264 slow，两遍，52.5 Mbps | 13.06 MB | 0.9844 | 42.16 dB |

![第 810 帧的轮圈、车漆和树叶对照](images/Cinema/Compression.png)

左侧是旧参数，右侧是新参数。按原尺寸查看第 810 帧，轮圈和漆面高光仍可辨认，细枝略有柔化。短样本只覆盖一个白天镜头，不能推算整片的实际大小或雨夜画质。正式编码按 120 秒统一分配码率。

## 复现同机位对照

以下命令在 HuangpuGT 目录执行，要求可用的图形显示服务及支持 Forward+ 的 Vulkan 或 Metal 驱动。无显示器的 Linux 可使用 Xvfb 和软件 Vulkan。纯 headless 仅用于导入与非图形测试。对照测试使用 Xvfb 时请准备至少 2560 × 1440 的桌面。

```bash
set -euo pipefail
python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
python3 cloud/test_master.py
bin="${GODOT_BIN:-$(command -v godot || echo "$PWD/.cache/godot")}"
mkdir -p review/baseline
git -C .. archive c823564:HuangpuGT/game | tar -x -C review/baseline
"$bin" --headless --path review/baseline --import
for scene in review/baseline game; do
  "$bin" --path "$scene" --rendering-method forward_plus --resolution 2560x1440 \
    --audio-driver Dummy --disable-vsync --max-fps 0 --script "$PWD/cloud/reference.gd" \
    -- check "$PWD/review/compare/${scene##*/}" "$PWD/film/frames/views.csv" 385,493,60,682
done
```

## 云端显示与退出检查

云端有 4 核 CPU、16 GiB 内存，无独立显卡。使用 Vulkan llvmpipe 逐帧离线渲染。60 Hz 指回放时间步，云端的实际渲染速度远低于每秒 60 帧。

复查时，多个 2560 × 1440 窗口共用 1600 × 900 的虚拟桌面，有任务在最后一帧落盘后无法正常退出。单独运行小桌面也遇到过相同情况。改用独立的 2880 × 1620 桌面后，连续帧测试正常退出。引擎退出仍可能报告 7 个纹理 RID 未释放，原因待查。超过完成标记后的 90 秒仍未退出会拒收该批。该计时从写完图像和轨迹后才开始。

Linux 安装 Xvfb 和 Vulkan 驱动后，可使用 [record.sh](../cloud/record.sh) 分配独立显示器。它不改变渲染器或图像尺寸。可用 `XVFB_BIN` 指向手动安装的可执行文件。

```bash
bash cloud/record.sh stills --frames 450 2250 2550 6450
bash cloud/record.sh record --range 1948 1951
python3 source/tour_film.py verify --range 1948 1951
```

[第 1948 至 1950 帧的编码测试](verification/cinema-codec.json) 使用三张连续的原生图像及同一时间段的声音，检查 60 fps、色彩标记、音画格式和时长。另用一秒测试信号检查编码器，使用损坏、错尺寸、重复和过期图像检查拒收逻辑。连续三帧和一秒测试信号均不代表完整影片已验收。

## 正式录制和预览

准备 Python 3、Pillow、NumPy、SciPy、FFmpeg 及 ffprobe。FFmpeg 需要 libx264、AAC、drawtext、ssim 及 DejaVu Sans 字体。拼接展示图需 ImageMagick 7。预先留出足够空间存储 7,200 张高质量 JPEG、音轨和成片。

```bash
# 先看分镜。编号以每秒 60 帧计算，0 为第一帧。
python3 source/tour_film.py stills --frames 450 2250 2550 6450

# 连续短区间，含开始帧，不含结束帧。
python3 source/tour_film.py record --range 1948 1951
python3 source/tour_film.py verify --range 1948 1951

# 已经分段录完原始素材的工程可单独补拍第 2 镜。重拍时加 --retake。
bash cloud/record.sh rolling

# 整片 record 或 all 也会自动采集或复用前轮镜头。
# 按镜头分批，已通过验证的完整批次可以跳过。
python3 source/tour_film.py record
python3 source/tour_film.py verify
python3 source/tour_film.py encode
python3 source/tour_film.py gallery
```

- **正式路径**。`review/master60/<版本指纹>/` 保存录制日志、抽帧 PNG 和连续帧。指纹覆盖游戏根目录的资源、脚本和母版采集器。前轮跟拍在同一目录的 `rolling/` 下单独保存。基础录制的 `stills` 和分段 `verify --range` 只检查原始素材，完整 `verify` 和 `encode` 会检查补拍镜头。换镜头及跳帧后预热 14 次，前 10 次降低主视口开销，反射探针独立绘制。随后以 1∶1 解析度稳定 4 次并采集下一帧。每次采集验证渲染器、尺寸、缩放、探针和抗锯齿。使用 `--retake` 强制重拍。
- **编码**。缺帧、哈希重复或不一致、黑场、分辨率错误、时间戳与镜头编号错位都会中止。使用完整轨迹生成 48 kHz 双声道音频，以 60 fps 读取原生图像，不做插帧或放大。编码后 ffprobe 重新计数，检查 BT.709、声画时长和音轨。通过后才写入 `build/HuangpuGT_Master_1440p60.mp4`。
- **低成本预览**。仅 `python3 source/tour_film.py all --preview` 会走独立的 OpenGL 720p24 流程。预览素材写入 `review/preview/`，影片写入 `build/HuangpuGT_Preview720p24.mp4`。旧 `review/production/` 和既有 MP4 均保留。

录制参数只保证技术规格。正式发布前要复查各个镜头的开头、中段、末尾与连续回放，特别是第 5、9 秒的切点、轮圈旋转、反光跳变、夜间道路亮度和相机穿插。对照首版视线和主体轮廓，分别检查窗格是否闪烁、暗部是否仍可分辨轮毂，以及交通车是否遮挡主车。原始测试见[游戏包解压后的云端记录](verification/cinema-cloud.txt)。

### 固定机位检查

运行 `python3 cloud/visual_check.py` 读取仓库中的两张福州路实渲图。重拍后可传入 `--before review/compare/baseline/ref0385.png --after review/compare/game/ref0385.png`。此检查仅适用于首版第 385 帧的原生 2560 × 1440 图像。

[检测记录](verification/cinema-visual.json) 比较环球金融中心顶部开口与主体的灰度差、车门暗部均值和两只车轮区域的灰度标准差。用缺少幕墙的中间图测试时能触发告警，复拍图通过。这个检查只捕捉特定的缺面或明显失光，不能衡量真实感，也不能推广到其他机位。
