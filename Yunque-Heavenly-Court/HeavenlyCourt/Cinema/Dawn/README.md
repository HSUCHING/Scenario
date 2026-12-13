# 云阙 · 晓霁

本阶段从[照雪 R12](../Pass/README.md)分出。每轮独立保存工程，上一版保持原样。见[改动与盲审原文](审片记录.md)。已生成的静帧与构建日志各自按版本存放。

## 工程与复现

母版来自提交 `56765bf4fd90bc161f61cfdb8d4526619649bb01`，文件 `Pass/云阙_照雪_R12.blend` 的 SHA-256 为 `9b5e79b292705b815fb4f131db7d8adb08ef8660d6b882e97f1fe14021aa1b99`。使用 Git LFS 取回二进制文件，保留项目内各阶段脚本。构建脚本先核对母版摘要，再按序应用从 R13 到目标版本的改动。Blender 的内部标识和时间等会影响文件字节，校验交付文件应使用仓库已有的清单。

在独立副本的 HeavenlyCourt/Cinema 目录，依照[原环境说明](../技术与复现.md)准备 Blender 5.3.1、匹配的 bpy 和 NumPy。先运行清单校验，再把待重建版本的同名工程和对应 review 子目录移至副本外。构建器拒绝覆盖工程，渲染器会跳过尺寸和首尾标识符合条件的已有 PNG。工程内保留全部布景，打开后用 Shift + 左方向键回到片头，空格预览。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c SHA256SUMS
r=13
python Dawn/src/build.py "$r"
for test in snowcheck gesture audit contact flightcheck aircheck
do
  python "Dawn/src/$test.py" "$r"
done
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Dawn/src/stills.py -- "$r"
```

摄影机于第 1、121、265、361、529 帧切换，项目为 1920 × 1080、24 帧/秒，共 720 帧。主机配额为 4 核 CPU、16 GiB 内存，无独立 GPU 和显存。审片脚本按 OptiX、CUDA、HIP、oneAPI、Metal、CPU 的顺序探测，本机实际使用 CPU。审片采用 1280 × 720 的 Cycles 与 AgX，最多 14 个采样，3 次反弹，体积最多 72 步，OIDN 降噪。为控制内存，仅在审片进程中隐藏另一处院落，保留共用环境与雾，将细分限制为一级。间接光、远处遮挡、细节和反射可能与完整场景有差异。

## 检查范围

工程回读检查内嵌资源、摄影机切换和完整时间轴，逐帧测量中心与四角共 3,600 条视线。每只鹤以五个固定顶点对静态场景做帧间射线检查。雪阶与鞋底在前 264 帧取样，雪团测量中心线底点与原地表的相对高度。礼佛动作跟踪脚底与头顶。另对第二镜的六组祈带和第三镜的十二支烛焰逐帧测量固定点和末端位移。所有检查均有取样范围，不能排除未测边缘、移动物体之间或两帧之间的相交。
