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
