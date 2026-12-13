# 浦江昼行 · After Hours

2026-12-14 · 从 [c823564](https://github.com/HSUCHING/Scenario/commit/c823564) 接续。所有路径相对于 HuangpuGT/。首版四个 Blender 文件、车模和街景 GLB、两份逐帧表均保留。启动时由 Godot 组合新版本。第一版的 [制作记录](CONVERSATION.md) 保持原样。

[驾驶说明](../使用说明.md) · [角色](DRIVER.md) · [地图与许可](ROUTE.md) · [配乐](MUSIC.md) · [首版技术说明](TECHNIQUES.md)

## 先看画面

| 车内与车外 | 城市 |
| --- | --- |
| [![驾驶员](images/AfterHours/Driver.jpg)](images/AfterHours/Face.jpg) | [![建筑正立面](images/AfterHours/Elevation.jpg)](images/AfterHours/Elevation.jpg) |
| [![外滩发车](images/AfterHours/Dawn.jpg)](images/AfterHours/Dawn.jpg) | [![高架](images/AfterHours/Elevated.jpg)](images/AfterHours/Elevated.jpg) |
| [![座舱](images/AfterHours/Wheel.jpg)](images/AfterHours/Wheel.jpg) | [![外滩灯光](images/AfterHours/Quay.jpg)](images/AfterHours/Quay.jpg) |

正立面是专为核对 [原参考图](images/Bund.png) 搭建的 Cycles 展示场地。驾驶画面由游戏生成。建筑另有 [旧版与新版的同机位对照](images/AfterHours/Architecture.jpg)、[门廊](images/AfterHours/Portico.jpg) 和 [钟塔](images/AfterHours/Clock.jpg)。人物 [正面偏侧](images/AfterHours/Cycles_Face.jpg) 与 [侧面](images/AfterHours/Cycles_Profile.jpg) 使用 Blender 中车辆和驾驶员的真实几何渲染。

[驾驶员前后对照](images/AfterHours/FaceCompare.jpg) 的左侧为首次低马尾版本，右侧为同发型的精调版本。两次渲染使用相同摄影机、照明和坐标。另见 [驾驶员和方向盘](images/AfterHours/Cycles_Driver.jpg) 和 [车身侧后方](images/AfterHours/Cycles_Roadster.jpg)。

## 云端验收

- [整包解压验收记录](verification/cloud-after-hours.txt) 在空导入缓存下执行。Godot 4.7.2 完成 3,700 步首版驾驶测试。西行和东行通过正常物理积分器分别用 40,615 和 40,980 步到达距主线终点 6 米的停车位置。检查覆盖眨眼、转向、驾驶席遮挡、降雨残留、暂停、昼夜配乐、照明及 2,880 个时间点的相机和车身变换。
- [新版合成文件](../HuangpuGT_AfterHours.blend) 由 bpy 5.3.1 重新载入，[检查输出](verification/after-hours-set.txt) 为 798 个对象、26 张打包图像、无外部库依赖。首版的两栋楼已在渲染和视窗中隐藏。该文件仅为外滩静态布景。Godot 可驾驶场景请打开 [project.godot](../game/project.godot)。
- 新建空缓存时原有 HDR 文件会提示忽略 GAMMA 和 PRIMARIES 两项头信息。云端对早期版本做过 Vulkan Forward+ 抽帧，关闭时有 7 个纹理 RID 的告警。最终近景及影片使用 OpenGL Compatibility，尚未验证最终版在独立显卡上的帧率。

## 工程评估与交接

首版最适合继续使用的部分是车辆独立的内饰、轮组、方向盘和相机节点，以及可回放的驾驶轨迹。车身有 230,239 个三角形，靠近时仍可见程序化曲面过渡。外滩旧立面主要靠规则窗格和色块，建筑近景缺少进深。第一版只有白天，驾驶位空置。本轮把主要成本放在近镜头最容易发现差异的驾驶员、汇丰大楼和海关大楼上。

| 子系统 | 入口与取舍 |
| --- | --- |
| 驾驶员 | [driver.py](../source/driver.py)、[driver_textures.py](../source/driver_textures.py)、[Complexion](../game/Complexion.gdshader)、[Flyaways](../game/Flyaways.gdshader)。成年女性，保留金色耳坠、米白针织和红色短手套。面颊与颏部调整在三维网格中进行，贴图按眉眼、鼻翼及唇角投影。角色共有 233,916 个三角形。低马尾随头转动，发丝没有独立动力学。眨眼采用可重复时间序列，闭合 70 毫秒，复位 120 毫秒。 |
| 车辆 | [Drive.gd](../game/Drive.gd) 在原车挂接驾驶员和车内数字时速。驾驶席相机仅保留手臂，外部可见全身。双手随方向盘变化，在 ±0.5 弧度饱和。交通车复用原车，尚无独立角色。 |
| 历史建筑 | [Landmarks.gd](../game/Landmarks.gd) 在运行时隐藏 26 个旧网格，加载 [HSBC](../source/hsbc.py) 和 [Customs](../source/customs.py)。前者 461,196 个三角形，包括柱头、檐口、拱门、穹顶和绿篱。后者 161,784 个三角形，包括四面钟盘、数字、门灯和基座。钟针固定在约 10:08。侧面和进深按正面参考推定。其余建筑没有逐栋重制。 |
| 天气 | [Weather.gd](../game/Weather.gd) 驱动天空、太阳、环境光、雾、车灯、窗灯、路灯和雨丝。六盏局部灯在车前附近复用。降雨和路面含水量分开处理，完全湿润时制动力和横向加速度上限降低 24%。降雨为外景粒子效果，尚无挡风玻璃水滴、雨刷或自动合篷。 |
| 高架 | [Expressway.gd](../game/Expressway.gd) 加载两条主线，[Viaduct.gd](../game/Viaduct.gd) 构建桥体、蓝色护栏、车道、灯具和路牌。[CityBlocks.gd](../game/CityBlocks.gd) 使用地图轮廓和估算高度。树木复用原有 ProcThreeTree 网格，经空间筛选后以 MultiMesh 分区显示。 |
| 视听 | [Tour.gd](../game/Tour.gd) 用秒定义 23 个镜头。前 40 秒在外滩，第 40 至 94 秒选取延安高架西、东行多个区段，最后回到外滩。使用剪辑跳转，两分钟内没有逐米跑完全程。游戏按夜色自动混曲，影片按 67 至 77 秒的过渡区间混音。 |

## 1:1 范围

地图数据 © OpenStreetMap contributors，[版权与许可](https://www.openstreetmap.org/copyright)。按 WGS84 平面投影，1 游戏单位等于 1 米。延安高架路西行主线 13,580.59 米，东行 13,613.78 米。相对输入折线的最大平滑偏差为 1.24 米，不能当作实地测量误差。桥面统一高 11 米，名义车道宽 3.46 米。匝道为背景，地面道路和立交简化，外滩计时环线与高架通过按 V 切换。上海其他高架线路尚未建成。地图数据库与准确信息见 [ROUTE.md](ROUTE.md)。

## 从干净目录复现

游戏运行只需要 Godot 4.7.2 和 game/。macOS 启动入口会先让 Godot 检查全部资源。云端使用 Linux x86_64，4 核 CPU 配额，16 GiB 内存，无硬件图形加速。系统 Blender 4.3.2 可生成角色和建筑模块。读取首版 Blender 5.3 存档和 Cycles 去噪使用 bpy 5.3.1。影片脚本依赖带 x264、AAC、drawtext 的 FFmpeg、ffprobe 及 Python 的 Pillow、NumPy 和 SciPy。地图提取依赖另见 ROUTE.md。

```bash
python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
python3 source/package_game.py
```

如需从脚本重做模型，先保存工作副本。下列前四步会覆盖相应的纹理、GLB 和独立 Blender 文件。使用成品模型时可跳过。图形资源改变后需重新导入。

```bash
blender -b -t 2 --python-exit-code 1 -P source/driver_textures.py
blender -b -t 2 --python-exit-code 1 -P source/driver.py
blender -b -t 2 --python-exit-code 1 -P source/hsbc.py
blender -b -t 2 --python-exit-code 1 -P source/customs.py
godot --headless --path game --import
```

安装 bpy 5.3.1 的 Python 可直接运行下列脚本。也可在带 OpenImageDenoise 的 Blender 5.3 中使用命令行参数 -b -P 运行。SAVE_SET 把驾驶员和两栋新楼附加进单独的街景文件，保留原来的游戏坐标和车内相机，供继续编辑。该文件是静态街景，高架和昼夜动画在 Godot 中实现。

```bash
WIDTH=2400 SAMPLES=8 python3 source/architecture.py
VIEWS=Face,Profile SCALE=78 SAMPLES=8 python3 source/portrait.py
VIEWS=Driver,Roadster SAVE_SET=Roadster SAMPLES=6 python3 source/portrait.py
```

如需重建高架绿化，在完成 ROUTE.md 的依赖安装和地图导出后执行 `PYTHONPATH=tools/survey/python python3 source/avenues.py`。如需重做两条原创器乐曲，执行 `python3 source/score.py`。预烘焙的街景反射可以运行 `python3 source/street_probe.py` 重建。

## 影片验收

[主片解码与校验值](verification/after-hours.json) · [轻量版解码与校验值](verification/compact.json) · [每五秒抽帧](images/AfterHours/Sequence.jpg) · [雨景](images/AfterHours/Rain.jpg) · [蓝调时刻](images/AfterHours/BlueHour.jpg) · [钟楼夜行](images/AfterHours/Nocturne.jpg)

主片为 H.264、1280 × 720、24 fps。全部 2,880 张源图通过长度、尺寸和 SHA-256 唯一性检查，视频解码 2,880 帧。音频为 48 kHz 双声道 AAC，音画各 120.000 秒。FFmpeg ebur128 测得综合响度 −14.3 LUFS，真峰值约 −4.2 dBTP。轻量版沿用原音轨，码流哈希与主片一致，分辨率、帧数和时长相同。检查了各场景抽帧、相邻帧亮度变化和眨眼近景。软件渲染下发丝、树叶和远处灯窗仍有锯齿，近距离驾驶员特写另外开启了多重采样。

逐帧的时间、速度、座舱视角和雨量存入 [after-hours.csv](../film/frames/after-hours.csv)。无需录制图像也能用 `mkdir -p review` 后接 `python3 source/soundtrack.py --csv film/frames/after-hours.csv` 重建影片混音。镜头和车身轨迹通过 [Tour.gd](../game/Tour.gd) 采样。为遵守成片发布约定，未将 MP4 推送至仓库。

## 两分钟演示录制

录制使用真实图形上下文。无显示器的 Linux 可使用 Xvfb。关闭帧率限制，按指定的时间步逐帧保存，编码后固定 24 fps。CPU 录制采用 Godot Compatibility 和软件 OpenGL，使用街景球形反射贴图、单级阴影，驾驶员特写使用二倍多重采样。正常游戏默认 Forward+，会使用动态反射探针。实际硬件帧率和 macOS Metal 仍待实测。

```bash
LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 xvfb-run -a python3 source/tour_film.py record
python3 source/tour_film.py encode
# 需要更新文档展示图时，安装 ImageMagick 7 后运行
python3 source/tour_film.py gallery
```

在原生图形环境中可用 `python3 source/tour_film.py record --forward`。用 `--range 120 216` 可单独重录驾驶员特写，区间含头不含尾。工作目录 review/production/ 中同一帧号的文件会被覆盖。重新开始整部影片时应使用空的工作目录，避免不同批次的音频轨迹重叠。每批同时写入车速、座舱状态及雨量。编码器检查全部图像的尺寸、文件尾和唯一性，生成 48 kHz 立体声混音，最后解码核对两路时长和帧数。输出在 build/HuangpuGT_AfterHours.mp4，仓库只留脚本、参数和截图。

## 下一轮建议

1. 角色先做表情、注视和握把接触测试，补足低马尾与头枕之间的动态避让。当前五官为按参考美术调整的游戏角色。
2. 用同一组可复现机位检查车门与翼子板的高光连续性，补座舱缝线、皮革微法线和玻璃多层反射。保留首版车模用于回归对照。
3. 选一段延安高架，与实地标高、匝道连接和沿线立面资料配准，再扩充其他线路。同步采集真实设备的图形和物理帧耗时，调整地标远景 LOD 与交通密度。
