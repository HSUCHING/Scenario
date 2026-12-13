# 车辆与环境原声

当前游戏和新录制的影片都没有背景音乐。游戏里按 **M** 切换静音，按 **P** 或 **Esc** 同时暂停驾驶与声音。日夜切换只改变照明和环境，不播放曲目。

## 游戏

[DriveSound.gd](../game/DriveSound.gd) 每秒生成 24,000 个立体声采样。发动机使用曲轴相位和不同燃烧阶次，负载改变排气声和进气噪声。速度控制轮胎滚动和风噪，驾驶席减弱外部声场。巡游车的距离和相对方向控制左右声道。高架有更强的风，湿路和正在落下的雨分别发声。游戏只创建一个引擎与环境声播放器。

## 两分钟影片

[混音程序](../source/soundtrack.py) 直接读每帧的时间、车速、座舱状态和雨量。使用 8 挡带回差的自动换挡模拟，保留换挡时的转速下落，避免低负载巡航一直维持高转速。桥面接缝按累计行车距离与 2.705 米轴距触发前后轮两次冲击。滨江远景在第 35 至 40 秒减弱引擎，保留远处车流。经过车辆的声像按剪辑安排。雨点、湿路喷溅和路面反射独立合成。

在 HuangpuGT 目录内执行以下命令。无需启动图形录制即可生成完整原声。第一步要求已安装 Godot 4.7.2。混音需要 NumPy 和 SciPy。

```bash
bash cloud/check.sh
python3 source/soundtrack.py
mkdir -p build
ffmpeg -i review/drive-sound.wav -c:a aac -b:a 256k build/HuangpuGT_DriveSound.m4a
```

测试产生的 `review/tour60.csv` 包含 7,200 行。正式录制会独立核验全部图像与逐帧数据，再用对应的 `trip.csv` 混音。输出 PCM 48 kHz、16 位、立体声。影片与实时驾驶均采用程序合成，未使用实车录音。两者在采样率、换挡模型与空间反射上有区别。

## 历史版本

已发布的 [After Hours](https://github.com/HSUCHING/Scenario/releases/tag/huangpu-gt-after-hours) 保留当时的画面与配乐。两条历史音轨保存在 `art/archive/`，原合成脚本 [score.py](../source/score.py) 只向这个目录输出。游戏包与录制程序均不读取归档曲目。

## 试听与验证

[试听文件的音视频校验记录](verification/drive-sound.json)

这轮用新轨迹生成 120 秒原声，转换为 48 kHz 双声道 AAC。FFmpeg ebur128 测得综合响度 −15.1 LUFS，真峰值 −6.0 dBTP。选听了外滩巡航、滨江远景和雨天驾驶席的片段。已经解码核对两份 720p24 试听文件，均为 2,880 帧、120.000 秒。两路原始视频流的 SHA-256 分别与更换音轨后的文件一致，证明试听用的画面没有被二次编码。

手头有旧发布版时，可以只替换声音。以下命令假定已将旧视频放入 build 目录，并完成上面的原声生成步骤。该命令只写入试听副本。

```bash
ffmpeg -i build/HuangpuGT_AfterHours.mp4 -i build/HuangpuGT_DriveSound.m4a \
  -map 0:v:0 -map 1:a:0 -c copy -map_metadata 0 -movflags +faststart \
  build/HuangpuGT_AfterHours_SoundReview.mp4
```
