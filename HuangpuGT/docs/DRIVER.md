# 驾驶员 Lian

[面部投影版](PORTRAIT.md) 收录了新头模、原图取色、眨眼检查和独立游戏包的导出方法。下文保留基础版的制作方法。

模型使用米制单位，原点和车辆一致。在 Blender 中车头朝 +Y，在 Godot 中车头朝 −Z。将 [Driver.glb](../game/Driver.glb) 作为车辆子节点，局部变换保持单位矩阵。若在 Blender 中工作，用「追加」载入 [Driver.blend](../art/Driver.blend) 的 Driver 和它的三个子对象，再把 Driver 挂到 Vantage 下。

| 节点 | 内容与使用方式 |
| --- | --- |
| DriverHead | 头颈、眼球、眉睫、耳饰和偏分低马尾。形状键 Blink 在 0 时睁眼，在 1 时闭眼。驾驶席视角同时隐藏 DriverHead 和 DriverBody，仅保留 DriverArms，避免视线穿过下颈。枢轴在颈根，适合轻微转头。马尾会随头一起移动。 |
| DriverBody | 针织衫、肩颈下段、裤装、鞋、腰带及三点式安全带。 |
| DriverArms | 上臂、前臂、皮手套。以方向盘旋转角除以 0.5，正值驱动 SteerLeft，负值取绝对值驱动 SteerRight，两个权重各自限制到 0 至 1。正角按 Godot 的 Vector3.BACK 轴定义。 |

## 重新生成

从 HuangpuGT 根目录运行以下命令。制作与回读使用 Linux 上的 Blender 4.3.2。脚本使用 Blender 自带的 NumPy。输入文件已包含在项目中，可离线运行。第二条命令会重新生成模型并覆盖同名文件。

```sh
blender -b -t 2 -P source/driver_textures.py
blender -b -t 2 -P source/driver.py
```

只改几何时可直接运行第二条。给第二条命令追加 `-- review` 会在保存完成后临时导入 game/car.glb，使用 game/day.hdr 渲染近景、侧面、后肩、驾驶席与转向检查图。输出位置为 review/driver/。检查车模和相机不会写回 Driver.blend。

[纹理脚本](../source/driver_textures.py) 以 [Lian.png](../art/Lian.png) 的 1774 × 887 像素排版为基准。左侧正脸的眉峰、眼角、鼻翼、唇线及下巴分别对应头模的三维坐标。脚本逐三角形计算 UV 像素的重心坐标，在面颊侧缘混入中间侧脸的皮肤采样，输出 driver_skin.jpg。参考图中正面肖像的褐色虹膜单独制成 driver_iris.jpg，映射在眼球前方的弧面上。driver_chestnut.jpg 取自侧面肖像耳后长发的多段采样，叠加沿发丝方向的细微明暗变化。三张图均嵌入 Blender 与 GLB。更换参考图排版时需同步修改采样坐标。右侧全身图用于指导发型轮廓、手套边缘、衣裤和手套比例。

[建模脚本](../source/driver.py) 复用 [car.py](../source/car.py) 开头的几何函数。头模使用 driver_head.json.gz 及对应的逐面角 UV 数据 driver_uv.json.gz。脚本进一步调整眼睑开合、面颊、下颌和嘴角，构建独立眼球与睫毛。发根到头顶用连续曲面，发梢用变截面曲线和细发丝。偏分头发收在后颈，马尾沿左侧头枕垂落。闭眼时睫毛随上眼睑移动，下眼睑向上收拢。车内可见的手掌和手指先体素合并，再计算转向形状键。实时模型达到最大形状键角度后，手部保持极限动作。

## 素材与来源

- art/Lian.png 是依据本次用户提供的人物参考制作的角色建模图。角色的眼部、头发和面部纹理由该图采样生成。
- 头部网格、默认 UV 和成年女性基础形态来自 [MakeHuman HM08](https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data) 的 3dobjs/base.obj 及 targets/macrodetails/asian-female-young.target。源文件头注明 2020 年 9 月以 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 发布，原作者与维护者包括 Manuel Bastioni、Data Collection AB、Joel Palmius、Jonas Hauquier。形态权重为 1，以眼球高度为原点截取头颈部分。保留的 UV 依照头面顺序排列。
- 肤色底层来自 [MakeHuman Community Skins 01](https://static.makehumancommunity.org/assets/assetpacks/skins01.html) 的 CC0 资源包。分别使用 onlytheghosts 的 Young Eurasian Female 和 Toigo 的 Light Skin with Natural Makeup，按 60% 和 40% 混合。driver_dermis.npz 只保存头部 UV 涉及的底色像素及索引，供离线烘焙。此底色素材的 CC0 标记仅适用于上述原始资产。

如需从上游底色文件重建 driver_dermis.npz，从 [CC0 压缩包](https://files.makehumancommunity.org/asset_packs/skins01/skins01_cc0.zip) 中提取 young_eurasian_female_diffuse.png 和 young_lightskinned_female_diffuse4.png，平铺放入 tools/driver/，再运行以下命令。

```sh
blender -b -t 2 -P source/driver_textures.py -- recrop
```
