# 驾驶员面部投影版

这次将原始参考图中坐在中间的成年女性作为贴图来源。保留驾驶员的偏分低马尾、金耳环、服装、驾驶位置和转向动作。模型内含纹理，可单独使用 [Blender 文件](../art/Portrait/Driver.blend) 或 [Godot 模型](../art/Portrait/Driver.glb)。

## 查看角色

[同机位正脸](images/Portrait/Front.jpg) · [同机位斜侧脸](images/Portrait/Turn.jpg) · [侧面轮廓](images/Portrait/Profile.jpg) · [眨眼检查](images/Portrait/Blink.jpg) · [游戏内近景](images/Portrait/Drive.jpg) · [车内 Cycles](images/Portrait/Car.jpg)

对照图左边是原版，右边是新模型。正面、转头与侧面使用 Blender Cycles 正交相机、相同的布光和采样参数。驾驶镜头采用 Godot Forward+ 第 450 帧，游戏内时间 7.5 秒。原生 1440p 录制按场景内容生成指纹，正在录制的旧工程保持独立。

## 在独立游戏包里使用

从 HuangpuGT 根目录运行以下命令。将生成的 ZIP 解压至空目录，用 Godot 4.7.2 打开其中的 game/project.godot，导入完成后启动游戏。按 F8 可查看驾驶员特写。工程保留车辆和环境声。

```bash
python3 source/likeness/check.py
python3 source/package_game.py --portrait
```

输出为 build/HuangpuGT_Portrait.zip。打包器在归档时选择新驾驶员。原 game/、art/Driver.blend 与旧渲染目录均保留。省略 --portrait 可打包原角色。新头模尚未用于原先启动的整部影片。

## 从脸部参考到三维模型

[Parkour 说明](https://github.com/petergpt/cpp-3d-styles/tree/56ae25c63f020ce4b848c5f6049349c96515fde3/films/parkour#how-the-picture-is-built) 记录了作者先跟踪 478 个面部点、再拆分姿态与表情的流程。作者明确说明原始图像、检测权重、拟合工具未发布。[面部实现](https://github.com/petergpt/cpp-3d-styles/blob/56ae25c63f020ce4b848c5f6049349c96515fde3/films/parkour/units/finale/face.hpp) 通过局部隆起与凹陷表现面部体积。这里独立实现了适用于本项目现有头网格的变形与贴图烘焙，未使用对方的人物、动画或视频。

1. 从角色设定图 art/Lian.png 左侧正面和原版正交实渲提取关键点，按两瞳连线对齐。用双侧中位数生成 [初始形变参数](../source/likeness/controls.json)。再根据原图中坐姿人物的眼睑、鼻底、嘴角和下颌位置调整。单张图无法测量背面或鼻尖真实深度，侧脸沿用原网格并通过实渲修形。
2. [头模脚本](../source/likeness/sculpt.py) 对 Basis 和 Blink 应用相同的局部形变。眼球、虹膜、睫毛分别处理。单独沿眉弓生成 430 根渐细眉毛，随头部转动。下颌只对局部顶点平滑。
3. [烘焙脚本](../source/likeness/bake.py) 在头模副本上额外建立两组投影 UV 及一组混合权重。用户提供的 1122 × 1402 原始参考图里，坐姿人物两瞳相距约 44 像素。采用原图眉眼、鼻翼、脸颊、唇部的颜色和明暗，保留原皮肤细节层。在发丝遮住的眉尾与太阳穴用同一张脸的另一侧作局部补偿。眼裂周围降低投影权重，避免把眼珠烘进闭合眼睑。单独采样画面右侧的褐色虹膜，映射到弧面。
4. 用 Cycles 的 Emit 烘焙到原头模 UV，输出 [2048 × 2048 脸部底色](../art/Portrait/lian_skin.png) 和 [128 × 128 虹膜](../art/Portrait/lian_iris.png)。两个 PNG 都已嵌入 GLB 和 Blender。分辨率是图集尺寸，原图中的低分辨率区域仍会偏软。参考图的局部阴影不能全部分离。头发、基础网格和底层皮肤的来源见 [DRIVER.md](DRIVER.md)。

## 复现与测量

有预烘焙 PNG 即可从基础头模重建。测试环境采用 Blender 4.3.2 导出，带 OpenImageDenoise 的 bpy 5.3.1 生成灯光检查图。原始合成图未随项目发布。需要重新投影时，将原图保存在本地被 Git 忽略的 review/likeness/reference.png，给第一条命令追加 `-- review/likeness/reference.png`。更换原图时需重新标定 UV 位置和遮挡区域。

```bash
blender -b -t 2 --python-exit-code 1 -P source/likeness/sculpt.py
python3 source/likeness/check.py
python3 source/likeness/studio.py -- art/Driver.blend review/likeness/original 720 8 front turn profile blink
python3 source/likeness/studio.py -- art/Portrait/Driver.blend review/likeness/projected 720 8 front turn profile blink half
DRIVER_VARIANT=portrait VIEWS=Face SCALE=78 SAMPLES=8 python3 source/portrait.py
```

可选测量使用 Python 3.12、MediaPipe 1.4.0、Pillow 与 NumPy。需将 [Face Landmarker float16 v1](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task) 存为 review/likeness/face.task，脚本会核对文件摘要。前两步只在重做初始参数时需要。

```bash
cd review/likeness
python3 ../../source/likeness/measure.py face.task sheet.json original/front.png
python3 ../../source/likeness/calibrate.py original.npz controls-candidate.json
python3 ../../source/likeness/measure.py face.task metrics.json original/front.png projected/front.png --seated reference.png
```

[实测记录](verification/portrait.json) 的每个数值是指定区域关键点的二维位置均方根误差，单位为各自瞳距的百分之一。检测全部 478 点，按固定的 90 个眉、眼、鼻、唇、轮廓点分组报告。数值越小表示这个机位下的投影越近。原图有轻微转头和遮发，测量对这些因素敏感，不能当作身份相似度、真实尺寸或所有镜头下的还原精度。

## 本轮检查

坐姿参考图的五组关键点在同一正面机位下都有改善。鼻部和下颌的测量仍受原图角度影响。侧面近看可见头颈色差，实时画面中的细发有锯齿。Godot 云端软件 Vulkan 在退出时仍提示 7 个纹理 RID 没有释放。

| 区域 | 原版误差 | 投影版误差 |
|---|---:|---:|
| 眉 | 4.96 | 2.43 |
| 眼 | 2.29 | 1.68 |
| 鼻 | 7.03 | 4.69 |
| 唇 | 4.82 | 2.22 |
| 脸部轮廓 | 15.60 | 6.79 |

[解包后测试](verification/portrait-test.txt) 覆盖完整一圈、两条高架主线、转向、座舱、时钟、灯光、降水、音频与 23 个镜头的逻辑检查。另在独立副本采集了一帧 2560 × 1440 的 Forward+ 实渲。原图只作为烘焙输入，未存入模型。保留预烘焙贴图、移走原图后，Blender 4.3.2 离线重建的 GLB 与原文件的 SHA-256 一致。
