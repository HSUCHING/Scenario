# 云阙 · 朝山

从 [钟山 R6](../Crest/README.md) 的独立二进制工程起步，保留历史版本。各版 Blender 5.3.1 工程均可独立打开，镜头从 1、121、265、361、529 帧开始。见[逐轮盲审记录](审片记录.md)。

[第一轮 R7](云阙_朝山_R7.blend) 包含新增的持伞人、外栈与二层石鼓。未通过实拍审查。

## 复现

请在独立副本中操作，保留 Cinema 相对目录，按 [运行环境](../技术与复现.md) 安装 Git LFS、Python 3.13、bpy 和 Blender 5.3.1。进入 HeavenlyCourt/Cinema，将待重建的朝山工程与对应轮次的 review 目录移到副本以外的空目录。生成脚本会拒绝覆盖工程，已有完整的 PNG 会跳过渲染。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
r=7
python Ascent/src/build.py "$r"
python Ascent/src/audit.py "$r"
python Ascent/src/flightcheck.py "$r"
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Ascent/src/stills.py -- "$r"
```

图像均为 1280 × 720，Cycles 和 AgX。当前宿主可用 4 个 CPU 线程，内存上限 16 GiB，未检测到独立 GPU。脚本检测 OptiX、CUDA、HIP、oneAPI、Metal 和 CPU。审片在内存中按镜头分开上下院，保留山体和共用雾层。体积上限 72 步，反弹上限 3，金身细分 1 级，降噪使用 OpenImageDenoise。减少的几何与反弹可能影响间接光、反射及暗部细节。保存工程保留五镜和全场景。

## 工程回读

R7、R8 审片每张最多 10 采样。五个镜头的起始姿态、焦距、景深和每帧中心与四角共 3,600 条视线写入 log。视线剔除云、烟、飞雪和飞鹤。另查 12 只鹤的翼尖等五处在可见区间内与静态网格的相交情况。射线抽查不能证明所有几何都不相交。

从 R8 起可用 `python Ascent/src/contact.py 8` 逐帧检查行人。脚步站位跟随约 40 厘米深、18 厘米高的石阶。检查器沿两只鞋底各 80 个顶点向实际石阶网格投射竖直射线，逐帧记录支撑期与摆动期最小间隙。仅测量石阶表面，不包含雪泥、袍摆或帧间的整段扫掠。每一级的姿势由脚、膝、腰、披风和手中伞的位置共同决定，未使用动作捕捉。

[第二轮 R8](云阙_朝山_R8.blend) 的 [落脚检查](log/steps-R8.json) 揭示了摆动期脚尖穿阶的问题。

## 五镜实时预演

预演从实际工程逐帧取摄影机、人物、伞、鹤群和幡面形态，按镜头裁剪、简化场景网格，保留空间深度。材质转为简化的颜色及发光参数，浏览器以 WebGL 2 绘制。日照、接触明暗、烟雪与远雾为实时近似，精细体积、反弹、景深和快门效果须在 Blender 中判断。小构件可能因简化而缺失，旋转限制在原镜头附近。网页使用原作《山风与钟声》，开始时静音，点击“开启原声”同步。播放速度受设备性能影响。

在 Cinema 目录以相同 Python 环境执行下列命令，r 指向已经下载的朝山版本，目标路径需为空。需有包含 libmp3lame 的 FFmpeg。生成工具只封装模型、动画、声音和播放器，无需先渲染逐帧图像。

```bash
tmp=$(mktemp -d)
python Ascent/view/extract.py "$r" "$tmp/world.json"
python Ascent/view/assemble.py "$tmp/world.json" "$tmp/云阙.html"
```
