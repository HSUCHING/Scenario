# 浦江昼行 · Huangpu GT

驾驶一辆红色 Aston Martin Vantage Roadster，从外滩出发，经过汇丰大楼与海关钟楼，在能看到陆家嘴的江边入弯。全长约 987 米的封闭计时赛道，支持四个驾驶视角和十段机位组成的 30 秒自动演示。

![游戏影片中的外滩驾驶画面](docs/images/Preview.jpg)

[制作对话 · 15 条原始消息](docs/CONVERSATION.md)　·　[模型、场景与算法](docs/TECHNIQUES.md)　·　[重建和测试](docs/BUILD.md)　·　[驾驶说明及素材出处](使用说明.md)　·　[验收记录](docs/VERIFICATION.md)

## 开始驾驶

用 Godot 4.7.2 打开 [game/project.godot](game/project.godot)，等首次导入完成后按 F5。macOS 也可运行 [启动游戏.command](启动游戏.command)。进入游戏后按 **WASD** 驾驶，**空格** 手刹，**C** 切换追车、驾驶席、引擎盖和低位跟拍，**Tab** 播放或退出演示，**R** 回到起点。按住鼠标左键可在车外转动视角。

## 可编辑工程

| 从这里打开 | 可继续制作的部分 |
| --- | --- |
| [game/Drive.gd](game/Drive.gd) · [主场景](game/Main.tscn) | 驾驶、计时、三辆巡游车、相机、HUD、实时声音和逐帧输出 |
| [art/car.blend](art/car.blend) · [车模 GLB](game/car.glb) | 车身、双座内饰、可转向的前轮与方向盘 |
| [art/Bund.blend](art/Bund.blend) · [街景 GLB](game/Bund.glb) | 外滩建筑、对岸天际线、路面、路牌、照明与 209 棵树 |
| [HuangpuGT.blend](HuangpuGT.blend) | 车辆和上海街景合成的静态场景 |
| [HuangpuGT_Drive.blend](HuangpuGT_Drive.blend) | Blender 5.3 原生动画，60 fps，第 1 至 1800 帧。打开默认位于第 399 帧 |
| [source](source) · [art](art) · [film/frames](film/frames) | 建模、植被数据、材质、动画转换、声音、编码和逐帧轨迹 |

## 两种画面

| Godot 实时画面 | Blender Cycles 精渲 |
| --- | --- |
| [![实际驾驶画面](docs/images/look6.41.jpg)](docs/images/MP4.jpg) | [![车内精渲](docs/images/Cycles_2.jpg)](docs/images/paths.jpg) |

[主片逐秒预览](docs/images/MP4.jpg) · [轻量版抽帧](docs/images/portable.jpg) · [交互检查](docs/images/keys.jpg) · [建筑立面参考](docs/images/Bund.png)

第一版连续影片由 Godot Forward+ 在 Metal 下逐帧输出。Cycles 路径追踪用于精渲静帧。原作者演示所用的 SmartImposter 分支未取得。赛道和地标经过艺术化压缩，车辆为非官方重建。车内仪表模型静态，动态读数由 HUD 显示。场景没有驾驶员、行人或开放道路网络。

工程包含生成影片所需的脚本与轨迹。参考视频、两版成片、逐帧 JPEG、压缩包、本机导入缓存和第三方工具安装包均未收录。

## Linux 开发检查

在仓库根目录运行以下命令。第一项只需 Python 3.9+ 标准库。后两项使用 Godot 4.7.2，首次安装需要访问官方发行文件，已有引擎可指定 `GODOT_BIN`。

```bash
cd HuangpuGT
python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
```

无窗口检查覆盖模型导入、整圈行驶、四个机位的相机位置和重置。光照、性能和画质需在图形环境另行验证。更详细的操作见[重建和测试](docs/BUILD.md)。
