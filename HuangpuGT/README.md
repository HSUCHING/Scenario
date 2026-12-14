# 浦江昼行 · Huangpu GT

[**下载《武康晨光 · 外滩星夜》MP4 · 1440p60 · 774.85 MB**](https://github.com/HSUCHING/Scenario/raw/refs/tags/huangpu-gt-wukang-1440p60/HuangpuGT/HuangpuGT_Wukang_1440p60.mp4) · [GitHub Release](https://github.com/HSUCHING/Scenario/releases/tag/huangpu-gt-wukang-1440p60) · [25 镜预览](docs/images/Wukang/Shots.jpg) · [回下载校验](docs/verification/wukang-download.json)

按 **F8** 播放 [《武康晨光 · 外滩星夜》](docs/WUKANG.md) 120 秒演示。红色敞篷车从武康大楼街角出发，初雨合篷，经过延安高架，停雨后收篷，深夜驶过外滩万国建筑群。影片只保留车辆和环境原声。按 **K** 可独立驾驶武康大楼街区。

[![武康大楼街角 · Godot Forward+ 实渲](docs/images/Wukang/Morning.jpg)](docs/WUKANG.md)

红色跑车参考 Aston Martin Vantage Roadster，车身、方向盘和座椅不显示品牌标志。外滩计时环线和延安高架双向主线可用 **V** 切换。

### 历史版本

[**下载《冬夜流光》MP4 · 1440p60 · 791.16 MB**](https://github.com/HSUCHING/Scenario/raw/refs/tags/huangpu-gt-winter-1440p60/HuangpuGT/HuangpuGT_Winter_1440p60.mp4) · [GitHub Release](https://github.com/HSUCHING/Scenario/releases/tag/huangpu-gt-winter-1440p60) · [25 个镜头预览](docs/images/Winter/Shots.jpg)

[**冬夜流光**](docs/WINTER.md) 采用 25 个镜头。新建的陆家嘴模型、车内外切换、外滩夜间灯光秀和圣诞街景均可在游戏中查看。

[![陆家嘴雨夜 · Godot 实渲](docs/images/Winter/Lujiazui.jpg)](docs/WINTER.md)

[首版同机位对照与 1440p60 录制](docs/CINEMA.md) · [After Hours](docs/AFTER_HOURS.md) · [驾驶员模型](docs/DRIVER.md) · [演播室参考版驾驶员与实渲](docs/RIVIERA.md) · [前一版投影贴图](docs/PORTRAIT.md) · [高架来源与精度](docs/ROUTE.md) · [车辆与环境原声](docs/MUSIC.md) · [原版渲染](docs/images/Preview.jpg)

延安高架数据 © OpenStreetMap contributors，按 [ODbL 1.0](https://www.openstreetmap.org/copyright) 提供。主线平面里程按米制原比例生成，地形、立交和沿线建筑仍有简化。

[![福州路 · 新版游戏实渲](docs/images/Cinema/Now0385.jpg)](docs/CINEMA.md)

### 渲染与工程

上图为首版轨迹第 385 帧在新版中的实渲。当前录制默认使用 Forward+、2560 × 1440、60 Hz 时间步。游戏和影片均已移除背景音乐。[上一版两分钟 1440p60 成片](docs/CINEMA.md#两分钟成片验收)已完成，MP4 为 788.05 MB，第 5 至 9 秒改为前轮跟拍。旧的 720p24 Release 保留原版内容。

[制作对话 · 15 条原始消息](docs/CONVERSATION.md)　·　[模型、场景与算法](docs/TECHNIQUES.md)　·　[重建和测试](docs/BUILD.md)　·　[驾驶说明及素材出处](使用说明.md)　·　[验收记录](docs/VERIFICATION.md)

## 开始驾驶

用 Godot 4.7.2 打开 [game/project.godot](game/project.godot)，等首次导入完成后按 F5。macOS 也可运行 [启动游戏.command](启动游戏.command)。进入游戏后按 **WASD** 驾驶，**空格** 手刹，**C** 切换追车、驾驶席、引擎盖和低位跟拍，**Tab** 播放或退出演示，**R** 回到起点。按住鼠标左键可在车外转动视角。**V** 选择外滩、延安高架西行或东行。**T** 选时段，**Y** 让昼夜自动变化，**G** 切换天气，**M** 切换静音。

| Godot 驾驶员 | Blender 建筑正立面 |
| --- | --- |
| [![晨光](docs/images/Cinema/Driver.jpg)](docs/images/Cinema/Driver.jpg) | [![外滩](docs/images/AfterHours/Elevation.jpg)](docs/images/AfterHours/Elevation.jpg) |

## 可编辑工程

| 从这里打开 | 可继续制作的部分 |
| --- | --- |
| [game/Drive.gd](game/Drive.gd) · [主场景](game/Main.tscn) | 驾驶、计时、三辆巡游车、相机、HUD、实时声音和逐帧输出 |
| [art/car.blend](art/car.blend) · [车模 GLB](game/car.glb) | 车身、双座内饰、可转向的前轮与方向盘 |
| [art/Bund.blend](art/Bund.blend) · [街景 GLB](game/Bund.glb) | 外滩建筑、对岸天际线、路面、路牌、照明与 209 棵树 |
| [art/Driver.blend](art/Driver.blend) · [角色 GLB](game/Driver.glb) | 低马尾、面部、手臂、服装和表情形状键 |
| [art/HSBC.blend](art/HSBC.blend) · [art/Customs.blend](art/Customs.blend) | 游戏加载时替换原版模型，原始街景保持可回溯 |
| [art/Pudong.blend](art/Pudong.blend) · [陆家嘴 GLB](game/Pudong.glb) | 东方明珠、三座摩天楼、滨江会议中心和周边街区 |
| [game/Tour.gd](game/Tour.gd) · [影片脚本](source/tour_film.py) | 25 个镜头及昼夜、雨量和湿度曲线 |
| [HuangpuGT_AfterHours.blend](HuangpuGT_AfterHours.blend) | 新版静态合成，含驾驶员、车辆、两栋新建筑和 26 张内嵌图片 |
| [HuangpuGT.blend](HuangpuGT.blend) | 车辆和上海街景合成的静态场景 |
| [HuangpuGT_Drive.blend](HuangpuGT_Drive.blend) | Blender 5.3 原生动画，60 fps，第 1 至 1800 帧。打开默认位于第 399 帧 |
| [source](source) · [art](art) · [film/frames](film/frames) | 建模、植被数据、材质、动画转换、声音、编码和逐帧轨迹 |

## 第一版归档画面

| Godot 实时画面 | Blender Cycles 精渲 |
| --- | --- |
| [![实际驾驶画面](docs/images/look6.41.jpg)](docs/images/MP4.jpg) | [![车内精渲](docs/images/Cycles_2.jpg)](docs/images/paths.jpg) |

[主片逐秒预览](docs/images/MP4.jpg) · [轻量版抽帧](docs/images/portable.jpg) · [交互检查](docs/images/keys.jpg) · [建筑立面参考](docs/images/Bund.png)

第一版连续影片由 Godot Forward+ 在 Metal 下逐帧输出。Cycles 路径追踪用于精渲静帧。原作者演示所用的 SmartImposter 分支未取得。赛道和地标经过艺术化压缩，车辆为非官方重建。车内仪表模型静态，动态读数由 HUD 显示。首版场景没有驾驶员、行人或开放道路网络。

工程包含生成影片所需的脚本与轨迹。参考视频、两版成片、逐帧 JPEG、压缩包、本机导入缓存和第三方工具安装包均未收录。

## Linux 开发检查

在仓库根目录运行以下命令。第一项只需 Python 3.9+ 标准库。后两项使用 Godot 4.7.2，首次安装需要访问官方发行文件，已有引擎可指定 `GODOT_BIN`。

```bash
cd HuangpuGT
python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
```

无窗口检查覆盖模型导入、整圈行驶、两条高架全程、转向与眨眼、天气、音频、相机位置、重置和两分钟演示。光照、性能和画质需在图形环境另行验证。更详细的操作见[重建和测试](docs/BUILD.md)。
