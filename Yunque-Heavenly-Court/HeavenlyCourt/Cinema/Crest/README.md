# 云阙 · 钟山

**R6 阶段交付，三轮均未通过实拍质量盲审。** 本次集中处理天宫上院，保留雪寺与崖阁原有分镜。未启动最终 30 秒高清渲染。可下载 [R6 编辑工程](云阙_钟山_R6.blend) 或 [三维动作检查页](动作检查.html)，对照 [本轮侧视](review/R6/F0432.png)、[本轮正面](review/R6/F0621.png) 和 [剩余问题](审片记录.md#本阶段停止点)。

该阶段从 [霁光 R3](../云阙_霁光_R3.blend) 继续，保留前作、低清动画与所有历史校验清单。版本号承接霁光。每轮由一名独立评审看两张匿名静帧。参见[盲审与改进记录](审片记录.md)。

## 本阶段文件

| 轮次 | 独立工程 | 侧视苍龙 | 正面金身 | 技术检查 |
| --- | --- | --- | --- | --- |
| 第一轮 | [R4](云阙_钟山_R4.blend) | [F0432](review/R4/F0432.png) | [F0621](review/R4/F0621.png) | [回读](log/R4.json) |
| 第二轮 | [R5](云阙_钟山_R5.blend) | [F0432](review/R5/F0432.png) | [F0621](review/R5/F0621.png) | [回读](log/R5.json) |
| 第三轮 | [R6](云阙_钟山_R6.blend) | [F0432](review/R6/F0432.png) | [F0621](review/R6/F0621.png) | [回读](log/R6.json) |

最新工程为 R6，374,896,821 字节。文件自含 31 张打包图像，无外部库或未打包路径。第 621 帧 Blender 统计为 21,082,955 个三角面，包含细分与当前可见的动画对象。下载后可对照 [Cinema 的校验文件](../SHA256SUMS) 或 [R6 回读记录](log/R6.json) 检查。若文件只有数百字节，请用 Git LFS 拉取对应二进制。

## 动画和工程

每个新版文件都是独立 Blender 5.3.1 工程。打开时在第 621 帧。第 432 帧观察苍龙，第 621 帧检查主殿与金身。使用时间轴拖动或空格播放。镜头切换仍为 1、121、265、361、529 帧，24 fps，30 秒。默认输出 1920 × 1080，Cycles、AgX，快门 0.48 帧，保留场景原有的体积、雪与烟的动画。

从前作的飞行代码重建两组丹顶鹤。第一组 5 只，第二组 7 只。飞行动作和形态键内嵌在各版文件的“过云”集合中，同一镜头里的飞行动画可单独修改。铜龙、金身和三名礼佛者为静态雕塑或尺度参照。前作 [896 × 504 运动预演](../motion/云阙_飞鹤_三维动画预演.mp4) 对应霁光 R3 的建筑和预演着色，不能用于检查钟山的画面。

### 快速检查 R6 的动作

将 [动作检查.html](动作检查.html) 下载到本地，使用支持 WebGL 2 的浏览器打开。页面在第 361～720 帧之间循环。可切换单鹤、群飞或风幡，拖动旋转，滚轮缩放，暂停后拖动时间轴。切换至第 529 帧时换组。页面不联网，单独显示运动构件，采用跟随视角与简化着色，不含庭院、云雾和电影镜头。完整五镜在 Blender 中查看。

[导出工具](src/motion_view.py) 从已保存的 R6 逐帧读取世界矩阵与形态键权重，嵌入基础网格、三角索引、形态键和漫反射颜色。布料使用加厚前的曲面。复建后在 Cinema 目录运行 `python Crest/src/motion_view.py /tmp/yunque-motion.html`。本次从 12 个时刻回查 367,200 个顶点坐标，最大世界位置差约 0.016 毫米。测试另覆盖 360 帧的播放数据、模型索引和着色器编译链接，未逐设备验证浏览器显示。

## 制作与核验方法

各轮均从校验过的 R3 原件出发，依次执行本阶段至目标版的所有改动。父级代码、几何库以及飞行脚本使用项目原有路径。输出前检查文件名，阻止覆盖历史工程。重新生成的二进制受 Blender 的序列化和环境影响，几何与参数应查回读日志。发布文件则以实际 SHA-256 验证。

使用 [霁光的 Git LFS 拉取和环境步骤](../技术与复现.md) 取回完整项目，进入 HeavenlyCourt/Cinema，激活安装了 [依赖](../scripts/requirements.txt) 的 Python 3.13 环境。以下示例在新建临时目录复建 R6。将变量 r 改成已交付的其他版本号即可。命令中的 blender 应指向官方 Linux 5.3.1 版。

```bash
set -e
trial=$(mktemp -d)
mkdir -p "$trial/HeavenlyCourt/Cinema/Crest" "$trial/HeavenlyCourt/production"
cp -R ../production/second ../production/verify.py "$trial/HeavenlyCourt/production/"
cp -R motion scripts 云阙_霁光_R3.blend "$trial/HeavenlyCourt/Cinema/"
cp -R Crest/src "$trial/HeavenlyCourt/Cinema/Crest/"
cd "$trial/HeavenlyCourt/Cinema"
export OPENBLAS_NUM_THREADS=1
r=6
python Crest/src/build.py "$r"
python Crest/src/audit.py "$r"
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Crest/src/stills.py -- "$r"
```

[回读脚本](src/audit.py) 检查图像、库链接、时间线、分镜、鹤群数量与局部翼尖运动，测量龙首与四组翻瓣的边界及非流形边。沿用原始核验脚本，检查每帧中心和四角的建筑视线。检查临时排除云、烟、雪和鹤群，不写回工程。测试没有覆盖每条像素射线、所有构件的碰撞、荷载计算或运动时闪烁。

[静帧脚本](src/stills.py) 按 OptiX、CUDA、HIP、oneAPI、Metal、CPU 的顺序选择可用设备。当前 Linux 环境没有独立 GPU，使用 CPU 4 线程、内存上限 16 GiB。在内存中暂时关闭下院 03 至 20 组以控制开销，金身细分保持 1 级，雾体最大 88 步，步长倍率 7.2，最大反弹 4 次，启用 OpenImageDenoise。该临时设置会影响画面中的间接光与反射。审片仅针对上院。检验构图和造型时应注意样本数、取景及降噪的影响。

需要离线比较时，在下载完整项目后进入 Cinema 执行 `python Crest/src/compare.py /tmp/zhongshan.html`，使用浏览器打开生成的单文件即可。

### 序列核查

从 R5 开始，回读脚本还对两组鹤逐只在镜头前段抽查一秒的局部形变，避免只测到滑翔片段。可运行 `python Crest/src/flightcheck.py 6` 对 720 帧检查显隐，在每只鹤身上固定五个采样顶点，依次追踪尾根、腿尾、喙、左右翼的帧间连线。飞鹤和体积从静态碰撞目标中剔除。报告记录相交线段、帧和命中对象，不等价于完整的连续体碰撞求解。图像中的可见性仍取决于取景方向和遮挡。R4 的两帧上限 12 采样，R5、R6 各上限 16 采样。


R6 在第 361～720 帧之间每隔三帧检查一次六面挂幡。相对初始位置，各幅上缘最大位移低于 0.01 米，下摆最大位移约 0.70～1.19 米。鹤翼形变、运动轨迹和摄影视线数值见 [R6 回读](log/R6.json) 与 [轨迹检查](log/flight-R6.json)。运动曲线修复独立保存于 [route.py](src/route.py)。这几项检查无法替代实拍质感审查。
