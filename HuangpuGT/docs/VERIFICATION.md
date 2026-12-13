# 第一版验证记录

当前默认流程见[首版对照及 1440p60 录制](CINEMA.md)与[车辆及环境原声](MUSIC.md)。

新版 [云端测试记录](verification/cloud-after-hours.txt) · [120 秒主片参数](verification/after-hours.json) · [主片截图](images/AfterHours/Sequence.jpg)

本页保留第一版记录。新版本的模型、昼夜天气、高架、120 秒影片及测试见 [After Hours](AFTER_HOURS.md)。

[项目首页](../README.md) · [技术方法](TECHNIQUES.md) · [复现命令](BUILD.md)

## 首版游戏与成片

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| 游戏导入及整圈驾驶 | 新解压工程在 Godot 4.7.2 跑 3,700 步。第 2,450 号采样位于回程街道，第 3,699 号采样时圈数为 1。重置后为 28 米、0 米/秒 | [驾驶输出摘录](verification/drive.txt) |
| 驾驶和视角 | 图形窗口模拟加速、左右转向、四视角、暂停、复位、演示及退出 | [按键采样](verification/input.txt) · [窗口画面](images/keys.jpg) |
| 逐帧输出 | 1,800 个 JPEG 均为 2560 × 1440，文件尾完整，SHA-256 互不重复 | [录制日志摘录](verification/capture.txt) · [检查程序](../source/encode.zsh) |
| 1440p60 主片 | 30 秒，H.264、AAC 双声道、48 kHz。ffprobe 解码计数为 1,800 帧 | [解码计数](verification/video.json) · [逐秒预览](images/MP4.jpg) |
| 1080p60 轻量版 | 30 秒，元数据中为 1,800 帧，核对了八个时间点 | [元数据](verification/light.json) · [抽帧](images/portable.jpg) |
| 声音 | 主片开头约 4.7 秒经过抽听，未全程逐秒审听 | [混音脚本](../source/mix.py) |

[首版交付物校验值](verification/original-SHA256SUMS.txt)对应原始两版 MP4、原始动画和压缩包。发布副本调整了 Blender 内的路径，不能用首版动画的哈希校验仓库副本。

## 可编辑工程

[Blender 回读摘录](verification/blender.txt) 中 `FILE` 后依次为路径、场景对象数、内嵌图片数、内嵌字体数和树冠实例数。四份工程已用 Blender 5.3 无界面重新打开。街景文件移除了两份未使用的内嵌字体，并从 BlenderCLI 写入的 5.4 Alpha 格式另存为 5.3。车体、静态场景、街景及动画均改用相对资源路径。验证时检查了外部依赖能在项目内找到。没有重新渲染整部影片。

[verify.py](../source/verify.py) 在十个时间线标记及各自后移 46 帧的位置取样，核对相机位置与方向、车身位置、右前轮滚转角，检查方向盘及四轮存在动画数据。共 20 个取样点，未逐帧比较所有物体的每个通道。

## 已知边界

首版 Mac 退出日志出现过纹理和 ObjectDB 释放警告，沙箱内还有系统证书读取提示。已完成的行驶测试与录制均正常结束。未做长时间帧率和内存压力测试。文档所列的 Linux 引擎安装、无窗口运行及建模工具链需在目标机器分别验证。仓库静态检查不代替图形验收。
