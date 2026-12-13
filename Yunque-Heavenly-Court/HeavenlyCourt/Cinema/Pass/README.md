# 云阙 · 照雪

本阶段承接[朝山 R9](../Ascent/README.md)，从已核验的独立二进制工程继续制作。保留朝山、钟山与霁光的源文件。本阶段[逐轮的改动和匿名盲审原文](审片记录.md)与审片 PNG 一起保存。

## 复现环境

主机拥有 4 个可用 CPU 线程、16 GiB 内存配额，没有独立显卡。本地使用 Blender 5.3.1、Cycles、AgX，在 [Cinema 的 Python 环境](../技术与复现.md) 中运行。每次运行都从 SHA256 值为 `235d4d714bea076d17139c2f9ea117f63494e9ecdb52de8f38c20ef4652d30b5` 的朝山 R9 起步，累积应用所选版本之前及当前的脚本。需要保留历史仓库目录和 Git LFS 实体文件。按以下步骤操作独立副本，在 HeavenlyCourt/Cinema 目录运行。将要重建的同名工程与对应 review 子目录移至副本外，脚本拒绝覆盖已有工程，遇到尺寸、首尾标识正确的审片 PNG 会跳过。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
r=10
python Pass/src/build.py "$r"
python Pass/src/audit.py "$r"
python Pass/src/flightcheck.py "$r"
python Pass/src/contact.py "$r"
python Pass/src/snowcheck.py "$r"
if [ "$r" -ge 11 ]; then python Pass/src/gesture.py "$r"; fi
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Pass/src/stills.py -- "$r"
```

## 画面与限制

工程为 1920 × 1080、24 帧/秒，1 至 720 帧，五镜从第 1、121、265、361、529 帧切换。按 Shift + 左方向键回开头，空格播放。快门时间调至 0.301 帧，减少上升运动中的拖影。

审片脚本依次检测 OptiX、CUDA、HIP、oneAPI、Metal 和 CPU。本机实际为 CPU。审片分辨率为 1280 × 720，最多 14 个采样、3 次反弹、72 步体积采样，启用 OIDN。为限制内存，审片时在内存中按镜头隐藏另一处院落，保留共用环境和雾层，金身细分限制为一级。朝山的审片脚本曾在雪寺镜头保留上院光轮，产生悬空圆环。本阶段让它和金身一起参与可见性切换。工程保存时两处院落均保留。远方遮挡、微小材质、间接光和反射可能与完整场景有差异。

工程检查包含全部镜头中心和四角的 3,600 条视线，跳过烟、云、雪和飞鹤。飞鹤检查跟踪每只鹤的五个顶点与静态建筑间的相交情况。脚步检查在前 264 帧中逐帧从鞋底采样至石阶。均为抽样测试，无法涵盖所有布料、帧间扫掠、积雪和物体碰撞。检查结果保存在 log。

碎雪检查对每个雪团的中心线底点沿竖直方向测量至下方原始地表的距离，取残雪和驳岸两者较高处作为接触面。此检查不覆盖整团的外侧轮廓。
