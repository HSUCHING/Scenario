# 运行、重建与影片输出

当前默认流程见[首版对照及 1440p60 录制](CINEMA.md)与[车辆及环境原声](MUSIC.md)。

本页保留第一版记录。新版本的模型、昼夜天气、高架、120 秒影片及测试见 [After Hours](AFTER_HOURS.md)。

[首页](../README.md) · [技术方法](TECHNIQUES.md) · [验收记录](VERIFICATION.md)

下列命令均从仓库中的 `HuangpuGT/` 目录执行。直接玩游戏只需 Godot 和 `game/`。修改建模脚本、重新生成纹理或录制影片时，请先保留一份工作副本。生成命令会覆盖同名 GLB、Blender 工程及两张轨迹表。

## 1. 先确认文件和引擎

```bash
python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
```

[assets.py](../cloud/assets.py) 使用 Python 3.9+ 标准库检查两个 GLB 的结构、车轮及方向盘节点、树木数量、天空文件和回放轨迹。它不启动 Godot。

[setup.sh](../cloud/setup.sh) 对 Linux x86_64 使用 [Godot 4.7.2 stable](https://github.com/godotengine/godot-builds/releases/tag/4.7.2-stable)。需要 Bash、curl、unzip 和 sha256sum。安装脚本校验官方压缩包的 SHA-256，将引擎放到本目录的 `.cache/godot`。如果系统已有同一版本的 `godot`，可以直接使用。也可在执行两条脚本前设置 `export GODOT_BIN=/path/to/godot`。离线环境需要预装对应版本。

[check.sh](../cloud/check.sh) 首先进行 Godot 无窗口资源导入。随后用 `-- check` 运行 3,700 步驾驶测试。检查实际输出里的圈数、相机位置有限性、重置里程 28 米和车速 0，并查看导入或脚本错误。日志在 `review/import.log` 和 `review/drive.log`。无窗口通过不代表已经验收光影、手感或帧率。

交互运行可在 Godot 编辑器中打开 `game/project.godot` 并按 F5，或在图形环境中运行 `godot --path game`。如果使用脚本安装的引擎，把命令中的 `godot` 换成 `.cache/godot`。macOS 可直接使用[启动脚本](../启动游戏.command)。

## 2. 单独编辑或回读 Blender 工程

Blender 5.3 可直接打开已附的四个工程。保持 `art/car.blend` 与根目录的相对关系。验证现有动画无需渲染。

```bash
blender -b --factory-startup --disable-autoexec HuangpuGT_Drive.blend --python-exit-code 1 -P source/verify.py
```

只修改跑车时从 `car.py` 进入，座舱和导出脚本共享其 Python 命名空间。`build` 写入 `art/car.blend` 和 `game/car.glb`。可选参数 `show` 输出工作室静帧，`show cab` 只渲染驾驶席。

```bash
blender -b --factory-startup --python-exit-code 1 -P source/car.py -- build
```

## 3. 重建树木和外滩

仓库含可直接布置的 `art/lane*.npz` 和贴图。仅重解已有三份 PTT1 时，安装 NumPy 与 Pillow 后运行 `python3 source/trees.py`。需要重新生成树形时才执行下面的 Node.js 步骤。第三方工具放在忽略目录 `tools/`。

```bash
mkdir -p tools
git clone https://github.com/SamG-Coder/ProcThreeTree.git tools/ProcThreeTree
git -C tools/ProcThreeTree checkout --detach a531b0581a56d02fed0d89df5c75b2a8316289de
npm install --prefix tools --no-save three@0.187.0 fflate@0.8.4
node tools/ProcThreeTree/scripts/ptt.js --catalog art/catalog.json
echo '{"species":"American Sycamore","seed":413,"profile":"game"}' | node tools/ProcThreeTree/scripts/ptt.js art/lane1.ptt
echo '{"species":"Oriental Plane","seed":312,"profile":"game"}' | node tools/ProcThreeTree/scripts/ptt.js art/lane2.ptt
echo '{"species":"Oriental Plane","seed":866,"profile":"mobile"}' | node tools/ProcThreeTree/scripts/ptt.js art/lane3.ptt
python3 source/trees.py
```

从 [BlenderCLI v0.3.0](https://github.com/SamG-Coder/BlenderCLI/releases/tag/v0.3.0) 获取对应平台版本，将 `BLENDERCLI` 设为该发行包的 `blender` 可执行文件。街景脚本依赖能显示路牌的中文字体和拉丁字体。Linux 可用 Noto Sans CJK 和 DejaVu Sans Bold，其他路径用 `HUANGPU_CJK_FONT` 与 `HUANGPU_LATIN_FONT` 指定。成品路牌已经转成网格。

```bash
"$BLENDERCLI" source/bund.py
blender -b --factory-startup art/Bund.blend --python-exit-code 1 -P source/stage.py -- export
```

首版街景由 BlenderCLI 的 5.4 Alpha 构建，原始导出和合成使用 Blender 5.3。跨版本打开可能提示差异。更新 GLB 后应重新执行 Godot 导入检查。修改赛道半径或长度时要同步 `bund.py` 中的 `route`、`Drive.gd` 中的 `point/angle/curve` 及演示轨迹。

## 4. 合成和回写关键帧

```bash
blender -b --factory-startup art/Bund.blend --python-exit-code 1 -P source/stage.py -- assemble
blender -b --factory-startup HuangpuGT.blend --python-exit-code 1 -P source/animate.py
blender -b --factory-startup HuangpuGT_Drive.blend --python-exit-code 1 -P source/verify.py
```

`assemble` 保存静态场景后退出。将其换成 `pictures` 会另外输出四个 Cycles 机位。脚本在有可用 Metal 设备的 Mac 上选择 GPU，在其他环境默认选择 CPU。相机动画读取 `film/frames/views.csv`。如果调整镜头时序，需同步 `animate.py` 中的时间线标记、`cloud/assets.py` 的切点、声音包络及验证依据。

## 5. 在有图形设备的机器上录制

以下为第一版使用的 Mac 图形参数。Linux 图形环境应移除 `--rendering-driver metal` 并使用本机支持的渲染后端。录制需要实际图形输出，留出数 GB 空间。`survey` 取关键帧，`controls` 用模拟按键验证交互，`film` 从头写入全部帧和两张 CSV。不要在保留唯一轨迹表的目录中尝试 `resume`，当前实现会重新打开并截断表格。

```bash
mkdir -p review film/frames
godot --path game --rendering-driver metal --resolution 1280x720 --disable-vsync --audio-driver Dummy -- survey
godot --path game --rendering-driver metal --resolution 1440x810 --fixed-fps 60 --audio-driver Dummy -- controls
godot --path game --rendering-driver metal --resolution 1280x720 --disable-vsync --audio-driver Dummy --max-fps 60 -- film
```

`film` 将内部视口设为 2560 × 1440。`--resolution` 控制窗口尺寸。确认 1,800 张图和完整轨迹后，在装有 zsh、NumPy、Pillow、FFmpeg（libx264、AAC）及 ffprobe 的环境运行下列命令。只有混音需求时可单独执行 `python3 source/mix.py`。

```bash
zsh source/encode.zsh
ffmpeg -nostdin -xerror -i HuangpuGT_1440p60.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset fast -crf 20 -maxrate 24M -bufsize 36M -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart -n HuangpuGT_1080p60.mp4
ffprobe -v error -count_frames -show_entries stream=width,height,codec_name,avg_frame_rate,nb_read_frames,duration,sample_rate,channels -of json HuangpuGT_1080p60.mp4
```

不同驱动、引擎版本、字体与编码器会影响结果。第一版的帧数、镜头顺序和尺寸是可以复核的基线，文件哈希用于识别原交付物。
