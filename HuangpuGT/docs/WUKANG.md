# 武康晨光 · 外滩星夜

[**下载《武康晨光 · 外滩星夜》MP4 · 1440p60 · 774.85 MB**](https://github.com/HSUCHING/Scenario/raw/refs/tags/huangpu-gt-wukang-1440p60/HuangpuGT/HuangpuGT_Wukang_1440p60.mp4) · [GitHub Release](https://github.com/HSUCHING/Scenario/releases/tag/huangpu-gt-wukang-1440p60) · [25 镜预览](images/Wukang/Shots.jpg) · [回下载校验](verification/wukang-download.json)

游戏中按 **K** 进入武康大楼街区，再按一次回外滩。按 **F8** 播放两分钟的昼夜演示。演示采用三处独立场景，在镜头切换时衔接道路。武康路口至外滩的市区道路没有逐米测绘，也不能在游戏里沿单一路线连续开完。

| 片中时间 | 路线与动作 |
|---|---|
| 0 至 30 秒 | 跟随敞篷车驶向武康大楼转角，沿淮海中路经过拱廊、圣诞树、灯串、花环和沿街店铺。切换前轮、侧面、驾驶席与高空机位。 |
| 30 至 40 秒 | 初雨，车速约 37 km/h。后窗弓架先升起，折叠篷展开并与风挡接合，随后升起侧窗。 |
| 40 至 83 秒 | 雨中驶上延安高架。约 64 秒短暂加速至 99 km/h，雨势在 81.5 秒降至零。 |
| 83 至 94 秒 | 车速约 40 km/h。先降侧窗，前缘解锁，篷架折回座后。路面仍有反光。 |
| 94 至 120 秒 | 先从江面看陆家嘴，再跟车经过外滩万国建筑群的亮灯立面。钟楼与穹顶入画时镜头升高。 |

## 电影机位实渲

以下为原生 2560 × 1440 试渲。点击图片可查看细节。

| 清晨出发 | 初雨合篷 | 雨中行驶 |
|---|---|---|
| [![街角](images/Wukang/Morning.jpg)](images/Wukang/Morning.jpg) | [![展开](images/Wukang/Closing.jpg)](images/Wukang/Closing.jpg) | [![闭合](images/Wukang/Shower.jpg)](images/Wukang/Shower.jpg) |
| 雨后解锁 | 软顶折回 | 夜抵外滩 |
| [![收起](images/Wukang/Retracting.jpg)](images/Wukang/Retracting.jpg) | [![折回](images/Wukang/BlueHour.jpg)](images/Wukang/BlueHour.jpg) | [![建筑灯光](images/Wukang/Bund.jpg)](images/Wukang/Bund.jpg) |

## 模型和动画

- [建筑设计参考图](images/Wukang-reference.jpg) 用于体量和细部设计。画面由真实的三维网格、材质、相机和光照生成。武康大楼的转角半径、窗间距和街景按画面估算，属于艺术复原。
- [Blender 脚本](../source/wukang.py) 沿圆弧和两翼连续建模，分层生成红砖墙、拱券、窗套、阳台铁艺、种植箱、老虎窗、檐口及屋顶。独立街景包含 419 个网格、693,448 个三角面，路段长度约 440 米，使用 [Wukang.blend](../art/Wukang.blend) 和 [Wukang.glb](../game/Wukang.glb)。街树实例复用原项目的 ProcThreeTree 模型，砖石和路面复用原工程纹理。
- [街道脚本](../game/Wukang.gd) 摆放 109 棵行道树，以及节日装饰。金色灯串沿骑楼垂落，路灯挂花环，树干点缀暖光。街道与外滩场景互斥显示。
- 主车和交通车共用去除品牌标志、尾部字标及号牌文字的模型。车身轮廓仍保留原设计特征。驾驶员保留，镜头不单独拍摄正脸。
- [软顶](../game/SoftTop.gd) 用三段定长弓架、各自的关节角和弧形截面生成面料、后窗与压边。侧窗从车门腰线升起。收放行程各约 8.3 秒，演示中分别从 30.65 秒、83.25 秒开始。自由驾驶根据降雨量自动收放。车篷采用运动学近似，未模拟原厂液压装置、独立舱盖或布料碰撞。雨点着色器排除座舱内的粒子。
- 原声根据逐帧车速、驾驶视角和雨量合成。可听见发动机、轮胎与路面、风、雨、车流、软顶电机及锁扣。无配乐。
- 延安高架地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。署名保留在说明和 MP4 元数据中。在线发布视频请同时展示这条署名。

## 云端重建

已有 GLB 时可跳过 Blender。首次准备素材请见 [BUILD.md](BUILD.md)。Linux 需 Godot 4.7.2、可用的 Vulkan 设备和 Xvfb，Python 还需 Pillow、NumPy、SciPy。FFmpeg 需支持 libx264、AAC 和 h264_redundant_pps 位流过滤器。完成游戏导入后，建议为录制额外预留至少 3 GB 可用空间。

```bash
# 可选，重新生成街区
blender -b -t 3 --python-exit-code 1 -P source/wukang.py

python3 cloud/assets.py
bash cloud/setup.sh
bash cloud/check.sh
python3 -m unittest discover -s cloud -p 'test_*.py'
bash cloud/record.sh stills --frames 76 2145 2800 5260 5350 6890
bash cloud/record.sh wukang
```

[演示轨迹](../film/frames/wukang60.csv) 每行依次为秒、米每秒、驾驶席标记和雨强。检查脚本另写入 `review/tour60.csv`。录制程序逐帧核对轨迹，按 25 个镜头独立录制和编码。每帧均来自 Godot Forward+ 的 2560 × 1440 视口，使用四倍 MSAA、FXAA、SSAO、反射探针和 4096 阴影图集。整片按 60 Hz 采样，不插帧、不借用前版画面。

[录制程序](../source/wukang_film.py) 在 `review/wukang/<场景摘要>/` 保存分镜文件、逐帧摘要、轨迹和压缩质量记录。再次运行会核对已完成分镜并继续。每个镜头经过两遍码率控制，编码后逐帧计算 SSIM，再清理当次临时帧。独立编码的片段可能采用不同的初始量化参数。封装前用 `h264_redundant_pps` 把差值写到切片头中，确认 25 个镜头的解码配置相同后复制视频流并加入连续的立体声音轨。分别核对封装前后的视频数据包和原分镜与成片的 7,200 帧解码像素，检查音画时长、色彩标记和 800,000,000 字节上限后生成 `build/HuangpuGT_Wukang_1440p60.mp4`。SSIM 只衡量编码保真度。

## 成片验收

[查看全部 25 个镜头](images/Wukang/Shots.jpg) · [车篷动作抽帧](images/Wukang/Roof.jpg) · [逐镜头质量记录](verification/wukang-master.json)

- 文件为 `HuangpuGT_Wukang_1440p60.mp4`，大小 774,845,165 字节。视频与音轨均为 120.000 秒。
- 7,200 个不同的原始画面，2560 × 1440，60 fps，H.264，BT.709。音频为 48 kHz 双声道 AAC。未使用旧版影片、补帧或背景音乐。
- 初次合并保留各片段独立参数时，解码器在切镜处报错。统一 H.264 图像参数后，7,200 帧解码像素逐帧与独立编码的分镜一致。相对编码前画面的平均 SSIM 为 0.972421。
- 全片亮度检查发现第 5 镜的座舱过曝和第 13 镜的车漆反射突变。两镜改用连续的 HDR 天空反射，重渲 600 帧。其余 23 镜沿用本次拍摄，质量记录保留各镜头对应的源文件摘要。
- SHA-256 为 `bda39b341725f7662cea0b6818a4766ceacc9fa627e2e2662cb103202c505457`。
