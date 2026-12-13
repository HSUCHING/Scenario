# 浦江昼行 · 驾驶员 Riviera

这版按新提供的演播室人像重做脸型和偏分发束。保留原驾驶员的低马尾、耳环、服装、手套和驾驶位置。模型由 [Blender 工程](../art/Riviera/Driver.blend)、[游戏模型](../art/Riviera/Driver.glb)、[皮肤贴图](../art/Riviera/lian_skin.png) 和 [虹膜贴图](../art/Riviera/lian_iris.png) 组成。基础素材来源及许可见 [驾驶员说明](DRIVER.md)。

[游戏第 450 帧](images/Riviera/Drive.jpg) · [车内 Cycles](images/Riviera/Car.jpg) · [偏转 7°](images/Riviera/Studio.jpg) · [正脸](images/Riviera/Front.jpg) · [转头](images/Riviera/Turn.jpg) · [侧脸](images/Riviera/Profile.jpg) · [眨眼](images/Riviera/Blink.jpg)

## 在游戏中查看

在 HuangpuGT 根目录执行以下命令。解压 build/HuangpuGT_Riviera.zip 至空文件夹，用 Godot 4.7.2 打开 game/project.godot 完成导入。按 F5 启动，按 F8 观看演示。第 5 至 9 秒是驾驶员特写。音频使用车辆及街道原声。

```bash
python3 source/likeness/check.py --riviera
python3 source/package_game.py --riviera
```

这个包将新模型放在 game/Driver.glb，去掉旧皮肤、虹膜及其导入记录，首次导入会从新 GLB 取出两张 PNG。仓库的 game/、旧角色以及先前录制中的 1440p60 镜头保持不变。游戏包可独立运行。用新角色重新录制影片时，应在独立项目副本中先完成导入，再按 [录制说明](CINEMA.md) 输出整套帧。不同版本的帧带不同的场景摘要，不能拼接。

## 建模及材质

本轮从 art/Driver.blend 的原始坐姿网格开始，保留同一拓扑。调整的位置以两眼中心为原点，用毫米表示。正面和转头对照均在 Cycles 下渲染，拼图左侧为 [上一版 Portrait](PORTRAIT.md)，右侧为 Riviera。偏转 7° 的单图用于接近参考机位。侧脸对照采用没有被长发挡住的一侧。另一侧的纯侧面可见发束遮住眼睛和部分脸颊。游戏画面与 Blender 布光独立。

- [脸部建模](../source/likeness/riviera.py) 为眼睑、眼球、虹膜和睫毛分别调整位置，维持眨眼时眼球回缩。修改鼻背和鼻翼的深度，收拢唇角，重新分配颧部、下颌和下巴的体积。闭眼形态与基础形态使用同一个变形函数。嘴唇后方用 48 个三角面构成凹入的口腔内壁，遮挡从斜角能看见的浅色缝隙。
- 通过眉弓射线采样贴合 430 根眉毛。前额的旧发根收进头发下方，增加随头部运动的 Parting 子网格，发束沿曲线生成，单独计算纹理方向。低马尾、双手、方向盘联动和耳环保留原位置。前发没有独立动力学。新增的发束和散发在近景下共 126,860 个三角面，整套驾驶员由上一版的 237,356 个三角面增至 364,264 个。此版优先用于近景，尚未为新增发束制作远景简化网格。
- [烘焙脚本](../source/likeness/bake.py) 用 Blender 着色节点直接采样 1672 × 941 原始图像。分区校正眉眼、鼻翼、唇线与眼睛连线的倾斜，在头发遮住的眉尾使用另一侧样本。眼裂、耳朵和颈部有独立遮罩。眼睛仍由几何眼球、弧面虹膜和高光组成。皮肤和虹膜分别以 2048 × 2048 和 128 × 128 烘焙。原图没有随文件发布。
- 参考图的脸宽约 100 像素，两瞳间距约 47 像素。单视图无法确定真实侧脸、后脑和遮挡区。放大后仍能看到成束的头发、头颈交界和柔化的肤质。局部明暗来自原图，不能完全分离出固有色。

## 重建和实渲

在根目录执行以下命令。导出使用 Blender 4.3.2。渲染使用带 OpenImageDenoise 的 bpy 5.3.1，CPU 模式。重建会覆盖 art/Riviera 下的同名模型，首次试验可在独立副本操作。

```bash
DRIVER_VARIANT=riviera blender -b -t 2 --python-exit-code 1 -P source/likeness/sculpt.py
python3 source/likeness/check.py --riviera
python3 source/likeness/studio.py -- art/Portrait/Driver.blend review/likeness/projected 720 8 front turn profile reverse blink
python3 source/likeness/studio.py -- art/Riviera/Driver.blend review/anchor/model 720 8 front studio turn blink half profile reverse other
DRIVER_VARIANT=riviera VIEWS=Face SAVE_SET=Face SCALE=78 SAMPLES=10 NTHREADS=2 python3 source/portrait.py
```

默认直接使用仓库中的预烘焙 PNG。若持有对应的演播室原图，可在第一条命令末尾追加 `-- review/anchor/anchor.png` 重新烘焙。原图只在本地使用，脚本验证其摘要与尺寸，防止误投影。导出的场景文件为 build/HuangpuGT_Riviera.blend。

## 测量与验证

使用 Python 3.12、NumPy、Pillow 和 MediaPipe 1.4.0，检测每张脸的 478 个关键点。将双瞳连线对齐到单位长度，取固定的 90 个点，按区域计算二维位置误差的均方根。表内单位为瞳距的百分之一，越小表示正面投影越接近。参考图有轻微转头，发丝遮住了一侧眉尾。测量只描述该视角的位置偏差，无法表示人物身份或主观相似度。

| 部位 | Portrait | Riviera |
|---|---:|---:|
| 眉 | 4.290 | 2.818 |
| 眼 | 1.965 | 1.391 |
| 鼻 | 5.361 | 3.987 |
| 唇 | 4.937 | 1.808 |
| 脸部轮廓 | 7.001 | 6.578 |

可选测量需新参考图和 [Face Landmarker float16 v1](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task)。运行后，数据文件和检测中间结果留在 review/anchor。

```bash
python3 source/likeness/measure.py review/likeness/face.task review/anchor/metrics.json review/likeness/projected/front.png review/anchor/model/front.png --riviera review/anchor/anchor.png
```

[测量数据](verification/riviera.json) · [解包测试](verification/riviera-test.txt)


本轮在与主片隔离的空目录验证。解包后运行 cloud/assets.py、cloud/setup.sh 和 cloud/check.sh，覆盖完整一圈、两条高架主线、转向、座舱、音频、天气、车灯和 23 个镜头的逻辑。另将两张 Godot 导入的 PNG 与烘焙输出逐字节比较。使用只包含脚本、基础角色和预烘焙贴图的独立目录重建 GLB，SHA-256 与交付文件一致。打包的驾驶员 Blender 工程只含皮肤、虹膜和栗色发丝三张图。

游戏第 450 帧沿用 Forward+、2560 × 1440、4× MSAA 和 FXAA。驾驶员特写先在第 450 帧完成 14 帧预热，在同一个镜头内另取第 320、521 帧检查遮挡，后两张复用反射探针。采样用的是测试副本，不会作为主片的录制帧。云端使用 llvmpipe 进行软件 Vulkan 渲染，退出时仍有 7 个纹理 RID 未释放的警告。复现单图时可直接在导入新角色的完整项目副本中运行 `bash cloud/record.sh stills --frames 450`。
