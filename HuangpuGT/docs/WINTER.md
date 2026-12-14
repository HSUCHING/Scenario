# 冬夜流光 · 浦江昼行

按 **F8** 播放 120 秒的游戏内演示，再按一次回到驾驶。按 **T** 可在自由驾驶中切换到夜间看灯光秀。外滩环线与延安高架仍是独立场景。

[![雨夜陆家嘴，第 5640 帧](images/Winter/Lujiazui.jpg)](images/Winter/Lujiazui.jpg)

## 片尾为何重剪

[上一版](CINEMA.md)第 94 秒之后两次从道路西侧看车与江对岸，地标、车的角度和前景行道树都很相似。上一版的断点还会重置外滩里程。现在把江面、路面、座舱、车侧和万国建筑群串成同一趟车程，跑车从 40 米处连续驶往 296.1 米处。街灯、树木和迎面来车的位置随里程推进。高架和外滩之间依然用电影剪辑衔接。

| 同一时间点 | 前版原始帧 | 冬夜流光 |
|---|---|---|
| 第 94 秒 | ![原版江边跟车](images/Winter/Before05640.jpg) | ![跨江看浦东](images/Winter/Lujiazui.jpg) |
| 第 118.83 秒 | ![原版仍是江边跟车](images/Winter/Before07130.jpg) | ![俯瞰外滩](images/Winter/LightShow.jpg) |

原始帧取自编码前的游戏画面，不包含淡出和字幕。新版第 5640 帧来自连续录制，第 7130 帧为按正片设置独立采样的实渲。

| [白天掠过东方明珠](images/Winter/Pearl.jpg) | [俯拍福州路口](images/Winter/Aerial.jpg) |
|---|---|
| ![明珠](images/Winter/Pearl.jpg) | ![夜间俯拍](images/Winter/Aerial.jpg) |
| [车内看圣诞树和灯串](images/Winter/Christmas.jpg) | [石材立面、车漆和轮毂](images/Winter/Run.jpg) |
| ![圣诞树](images/Winter/Christmas.jpg) | ![车身侧面](images/Winter/Run.jpg) |

| 时间 | 画面和运动 |
|---|---|
| 0–9 秒 | 晨光下的车头与前轮跟拍，第 5–9 秒保留前轮，已移除驾驶员正脸特写 |
| 9–30 秒 | 低机位看浦东，接车尾和驾驶舱 |
| 30–40 秒 | 俯拍车子沿弯道驶过，转到江面上空侧移，靠近东方明珠 |
| 40–94 秒 | 延安高架、阵雨与暮色。第 61–66 秒从约 81 加到 99 公里／小时，再平顺回落至约 79 公里／小时 |
| 94–98 秒 | 先用一个跨江镜头交代雨后的陆家嘴灯光 |
| 98–109 秒 | 贴路跟车、上空俯视、座舱内看节日街灯 |
| 109–116 秒 | 车侧跟拍转低机位车尾，经过亮灯的汇丰和海关大楼 |
| 116–120 秒 | 镜头从钟楼前向江面拉远，露出穹顶、钟面和成组的屋顶光束 |

片尾车速固定为 9.85 米／秒，约 35.5 公里／小时。全片不停车。高架的加速曲线用平滑阶跃函数求积分得到行驶里程，视角在提速时随车速变宽。声音使用同一时间轴的速度、车内外状态和降雨数据，只有引擎、换挡、滚动、气流、降雨和城市环境声。

## 模型与灯光

- [新建的陆家嘴工程](../art/Pudong.blend)和[游戏模型](../game/Pudong.glb)由[建模脚本](../source/pudong.py)生成。GLB 有 277 个网格、290,488 个三角面。东方明珠包含三脚支承、竖向筒体、串珠、菱形格架、环形观景层和天线。另有上海中心的扭转外壳、金茂逐级收分的塔冠、环球金融中心的镂空顶部、双球会议中心、滨江步道和远景街区。
- [幕墙材质](../game/Pudong.gdshader)按房间、部门和楼层分配亮窗，地标单独控制结构灯带。[江面材质](../game/Huangpu.gdshader)按视线方向、岸线位置和时间估算破碎倒影。远景楼群、比例与两岸距离采用艺术化布局，江面是近似反射。
- [外滩立面](../game/Landmark.gdshader)让石材、窗洞、檐口和金属装饰分别响应扫光。[屋顶光束](../game/FestivalBeam.gdshader)通过透明锥体、视角和高度衰减模拟，按时间摆动。灯光秀是游戏编排，未复刻某一次真实演出。
- [街道装饰](../game/Winter.gd)在部分人行道和灯杆放置八棵圣诞树、星顶、红金挂球、花环和灯串。静态枝叶与装饰物按材质合并，灯珠共用一张网格，光束用 MultiMesh。装饰不占用车道。
- 原版 Bund.glb 保留，游戏加载时切换天际线。历史 Blender 总场景保留原来的外观。新版可编辑的浦东模型独立存放，运行时合成发生在 Godot。

## 两分钟成片验收

[下载完整 MP4 · 791.16 MB](https://github.com/HSUCHING/Scenario/raw/refs/tags/huangpu-gt-winter-1440p60/HuangpuGT/HuangpuGT_Winter_1440p60.mp4) · [独立 Release](https://github.com/HSUCHING/Scenario/releases/tag/huangpu-gt-winter-1440p60) · [下载校验记录](verification/winter-download.json)

2026 年 12 月 14 日以独立标签 `huangpu-gt-winter-1440p60` 发布。影片位于标签内的 `HuangpuGT/` 目录，由 Git LFS 保存。请用 Release 正文中的下载链接。云端已从该链接读取整部 MP4，字节数和 SHA-256 与编码结果一致。前版标签 `huangpu-gt-1440p60-drive-sound` 保持不变。

[完整解码预览](images/Winter/Master.jpg) · [25 个镜头逐镜抽帧](images/Winter/Shots.jpg) · [逐镜头来源和哈希](verification/winter-edit.json) · [编码及全片解码记录](verification/winter-master.json)

2026 年 12 月 14 日，`HuangpuGT_Winter_1440p60.mp4` 完成录制和解码检查。共 120 秒、25 个镜头、7,200 个不同的原始画面。编码前逐帧核对来源和游戏时间轴，编码后得到 7,200 帧 H.264 视频，2560 × 1440、60 fps、BT.709。AAC 为 48 kHz 双声道。音视频时长均为 120 秒。实测 791,163,918 字节，低于 800 MB 上限。

对照编码前的图像序列，使用相同的淡入、淡出和色彩转换，逐帧计算 SSIM。全片均值为 0.973483，最低为 0.933717，位于第 2098 帧，按 0 起算。该数值反映压缩前后的画面保真度。建筑还原精度和艺术表现需另行判断。

SHA-256 为 `3815e5190e4ee303f947bdad8210f5cd588797d9c8687178645204c6a6e2b94f`。

## 本轮检查

2026 年 12 月 14 日，云端完成模型检查、导入、外滩一圈、延安高架双向全程和 25 个镜头测试。7,200 个时间点的车速均大于零，只有一次连续超过 24.05 米／秒。片尾逐帧核对实际里程与预期位置。18 个 Python 测试通过，涵盖编码预算、重复帧、声画轨迹错位、镜头衔接和暂存帧计数等情况。独立合成的 120 秒 PCM 原声峰值为 −5.57 dBFS。全片录制与压缩验收已完成。

[跨江试片校验记录](verification/winter-excerpt.json)仅覆盖第 90–96 秒。解码得到 360 帧、6 秒、双声道 AAC 48 kHz。试片与原始 PCM 同时段的样本相关系数为 0.9995。第 94 秒切换前后各 0.1 秒的四个 50 毫秒窗口均有连续声音。抽查第 5400、5526、5639、5640、5707、5759 帧，画面没有地图文字。

一次合片检查在加速段发现速度末位有差异。F8 的检查脚本先指定时间，再额外推进了 10 微秒。现在它与正式录制器都按帧号除以 60 直接取样。7,200 条记录的时间、速度、座舱和雨量字段逐项完全一致。新增测试还会主动构造相差 0.0001 米／秒的输入，确保程序能拒绝错误的声音轨迹。

## 复现与续录

从 HuangpuGT 目录运行。建模需要 Blender，已用 4.3.2 重建。直接运行游戏或录片可以使用仓库中的 GLB。录制需要 Godot 4.7.2、Vulkan Forward+、Xvfb、Python 3.9+、Pillow、NumPy、SciPy、FFmpeg、ffprobe 及 ImageMagick。云端使用 CPU Vulkan，未调用付费 GPU。

```bash
# 仅修改新建筑几何后运行，会重新生成 art/Pudong.blend 与 game/Pudong.glb
blender -b -t 3 -P source/pudong.py

python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
python3 -m unittest discover -s cloud -p 'test_*.py'
bash cloud/record.sh stills --frames 7130 6593 6455 6125 2210 5770
python3 source/winter.py all
```

在全新服务器上，最后一条会用当前场景录制全部 7,200 帧。重复执行可以接续已校验的整镜头。设备和场景改变时，游戏资源、引擎版本与输出设置都会影响画面。场景文件、录制脚本或模型指纹改变时，新录制切换目录，避免混用缓存。

本次云端剪辑使用 `python3 source/winter.py all --archive`。仅当机器保有上一版 1440p60 的原始 JPEG、逐帧记录和前轮素材时使用。保留 14 段共 4,440 帧，重新拍摄 11 段共 2,760 帧。新拍区间为 [9,14)、[30,40)、[61,66)、[94,120) 秒。从原始帧拼接，地图字幕和压缩均发生在上次编码阶段，旧 MP4 不参与拼接。代码核对镜头边界、分辨率、SHA-256、时间轨迹和图片唯一性。每一帧的速度、降雨与座舱状态均对照无窗口测试导出的[7,200 行时间表](../film/frames/winter60.csv)。四列依次为秒、米／秒、座舱标志和降雨量。

使用 `python3 source/winter.py status --archive` 查看已生成的正式帧和未验收的暂存帧。全量重渲时去掉 `--archive`。进度统计按文件计数，完整性以编码前逐帧校验为准。

输出路径为 `build/HuangpuGT_Winter_1440p60.mp4`。目标为 2560 × 1440、60 fps、4× MSAA 和 FXAA、BT.709、H.264 双遍压缩、48 kHz AAC 双声道，整个文件上限 800,000,000 字节。完成后检查时长、帧数、音视频流和逐帧 SSIM，在 `review/master60/<场景指纹前16位>/` 留下 `edit.json`、`verified.json` 和 `gallery/`。截图仅用于视觉检查。旧版的 788.05 MB 和 SSIM 只适用于旧片。

## 地图数据

延安高架地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。[可下载的衍生数据库](../game/yanan.json) · [提取脚本和数据说明](ROUTE.md)。影片画面关闭游戏 HUD，编码阶段不绘制文字。MP4 注释保留来源。在线发布时请将此署名、许可和数据链接放在视频旁可见的说明中。
