# 云阙 · 渡愿

**[30 秒手机 MP4 · 6.5 MB](yunque-r18-mobile.mp4)**　·　[30 秒预演 MP4 · 19.8 MB](yunque-r18.mp4)　·　[离线审片页](yunque-r18-screen.html)　·　[可编辑 R18 工程](云阙_渡愿_R18.blend)　·　[WebGL 互动预演](五镜三维预演.html)

下方为六秒无声节选。两份 MP4 都使用同一段实时三维动画和《山风与钟声》立体声音轨。如 GitHub 文件页不直接播放，可点 Download raw file 下载。离线审片页内嵌视频和七张原图，下载后用浏览器打开即可。

![雪路、香案与须弥殿](yunque-r18-sample.gif)

**三轮电影实拍质感盲审均未通过，已停止本阶段迭代。** MP4 供检查人物与摄影机运动。灯光和材质以 [七张 Cycles 审片图](关键帧.md) 为准。未启动 1080p 最终电影渲染。

![香前 F298](review/R18/F0298.png)
![金身 F621](review/R18/F0621.png)

[改动与独立盲审](审片记录.md)　·　[前作晓霁](../Dawn/README.md)

在原有四位拾级与过栈行人、两位提灯者和三位礼佛者之外，加入岑和衡两位成年主角。由供案前的一炷香连接雪寺与天宫。每一版均可单独打开，工程内有全部布景、人物与贴图。在 Blender 5.3.1 按 Shift + 左方向键回到片头，空格预览。第 1、121、265、361、529 帧切镜。1920 × 1080，24 帧/秒，720 帧。盲审通过前不制作高清成片。

## 角色与授权

- 集合 74、75 内各有 163 根骨骼，角色身高按 1.684 米与 1.821 米制作。形体保留完整拓扑，遮罩隐藏衣内皮肤，手部藏于袖中。眉、髻、垂发、步摇、交领、袖褶、腰带与披氅为实体网格。角色使用原创造型，未复制真人容貌。
- [MakeHuman](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data) 的 hm08 网格、形变目标、眼、骨架和权重来自该项目的 CC0 数据。按目标混合重算关节，并转为 Blender 的米制坐标和蒙皮。眼睑、眉、唇与视线分别控制。脸部使用次表面散射与局部微凹凸。
- [素材清单与哈希](assets/source.json)列出上游原始路径。肤色来自 MakeHuman Community 的 [CC0 包一](https://static.makehumancommunity.org/assets/assetpacks/skins01.html) 与 [CC0 包二](https://static.makehumancommunity.org/assets/assetpacks/skins02.html)，作者为 OnlyTheGhosts、Mindfront 和 Toigo。沿用的建筑、环境与片源见[历史说明](../README.md)。

## 工程与复现

[二进制记录](log/binaries.json)包含三份工程各自的哈希、压缩大小、展开长度和 Blender 版本头。在已取回全部 LFS 对象的副本内，安装 zstd 命令后可用 `python Vow/src/files.py` 重新读完压缩流。对 R18 共展开 1,004,415,783 字节，开头为 `BLENDER17-01v0503`。仅下载网页上的 Git LFS 指针无法打开工程。


母版为提交 `8993e4f9ee17a48817c3842439f94b1f05923849` 下的 `Dawn/云阙_晓霁_R15.blend`，SHA-256 为 `ab38deb5900a84e5b9a42568cedfda9d31bd5c38edbc7010c18b42ab50c48d72`。先用 Git LFS 拉取整个项目。在独立副本的 HeavenlyCourt/Cinema 目录按[环境说明](../技术与复现.md)准备 Blender 5.3.1、同版 bpy 与 NumPy。先核对 SHA256SUMS，再移走副本内待重建的同名工程和相应 review 子目录。构建器拒绝覆盖，按版本号从母版累计应用改动。内部时间与 ID 可导致重新生成的文件哈希变化。审片脚本会跳过已有且首尾、尺寸正常的 PNG。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c SHA256SUMS
python Vow/src/check_assets.py
r=18
python Vow/src/build.py "$r"
for test in snowcheck gesture audit contact flightcheck aircheck bridgecheck castcheck
do
  python "Vow/src/$test.py" "$r"
done
if [ "$r" -ge 17 ]; then python Vow/src/perform.py "$r"; fi
blender -b -noaudio --factory-startup -t 4 --log 'render,cycles' --log-level info --python-exit-code 1 -P Vow/src/stills.py -- "$r"
```

服务器配额为 4 核、16 GiB，无可用 GPU 或独立显存。按 OptiX、CUDA、HIP、oneAPI、Metal、CPU 顺序探测，实际使用 CPU。静帧使用 Cycles 和 AgX，1280 × 720，最多 14 采样，3 次反弹，体积 72 步，OIDN 降噪。仅在审片进程中隐藏另一处院落、将细分限为一级，远处遮挡、间接反射与发丝等可能与全量设置有差异。

[检查记录](log/)包括逐帧五射线、脚底与台阶、群鹤路径、幡尾、礼佛动作、主角骨架和眼睛相对位置。角色报告中的高度是从根骨到眼睛的纵向像素差，未做取景框裁切，角色在画外时也会记录。检查不能替代逐帧的衣物穿插或演技验收。

## 五镜与表演范围

| 片段 | 镜头 | 可以观察的动作 |
|---|---|---|
| 0–5 秒 | 雪路初见 | 岑先转头，衡稍后回应。两人留在雪地，前方的两位伞客登阶。 |
| 5–11 秒 | 入云栈 | 视线转向两位登栈旅人，穿过崖畔柱梁和祈带。 |
| 11–15 秒 | 一炷香 | 机位从香案旁横移，岑和衡对视，先后垂眼俯身。 |
| 15–22 秒 | 苍龙照壁 | 两人随镜头抬头，五只鹤从龙壁前飞过。 |
| 22–30 秒 | 须弥金身 | 转入金身正面，红幡翻动，七只鹤飞过，礼佛者错时行礼。 |

岑和衡的表演以视线、转头、呼吸、俯身、垂发和衣摆为主，站位随剪辑切换。未给主角制作连续走路、手指拈香、对白口型或完整布料碰撞模拟。西栈和石阶行走的是原有角色。R17 起加入的八位听钟者复用三套网格与动作，尚有重复感。金身、龙和莲座保持建筑雕塑的固定姿态。

## 预演的复现与局限

使用同一份 Python 环境，另备 Linux Mesa EGL、libGL、FFmpeg、FFprobe。在独立副本中先移开输出目录中同名的影片、GIF 和 HTML 文件，再按下列顺序操作。

```bash
tmp=$(mktemp -d)
python Vow/view/extract.py 18 "$tmp/world.json"
python Vow/view/verify.py "$tmp/world.json"
python Vow/view/assemble.py "$tmp/world.json" Vow/五镜三维预演.html
python Vow/view/record.py Vow/yunque-r18.mp4
bash Vow/view/mobile.sh 18
python Vow/view/check_video.py 18
python Vow/view/screen.py Vow/yunque-r18-screen.html
# 可选，在 Node.js 22 及以上版本模拟页面操作，仅对自行生成的页面执行
node Vow/view/check_controls.cjs Vow/五镜三维预演.html
node Vow/view/check_screen.cjs Vow/yunque-r18-screen.html
```

- [工程回读](log/R18.json)记录了第 192 帧的 25,876,751 个三角面、两套骨架与 34 张内嵌图像，无未打包文件路径或外链库。工程的布景完整保留。运行预演时按镜头裁掉视野外的大量网格并合并小倒角。离线互动页需支持 WebGL 2 和 DecompressionStream 的桌面浏览器，可开声、暂停、拖动微调观看角度。
- 预演保留原始的五条摄影机轨迹、逐帧姿态矩阵、骨骼权重、形态键和角色随动附件。以 16 位记录局部顶点位置，以 32 位网格索引支持发丝与眉弓。脸部和眼睛从工程内图像按 UV 采样，在表情变形和骨骼蒙皮后重算法线。衣内人体用遮罩裁面。
- [动画对照](log/viewer-R18.json)对 26 帧内的 68 个动态网格抽查 14,408,688 个顶点位置，最大偏差 0.159 毫米。比对关闭实体化、细分、倒角和遮罩，测的是动态基础网格的位置，无法衡量静态场景、材质和光照的误差。
- 互动页和录制程序共用同一批数据与 GLSL。静态网格投出 2048 像素日光深度图，简化主角脚下接触阴影，香前估算灯火、天光与反光。没有全场景运动物体投影，景深、烟雪、云雾、运动模糊、材质和间接光与 Cycles 审片渲染不同。
- 一次离屏录制输出 896 × 504 的 H.264 视频，AAC 双声道。640 × 360 版及六秒动图来自同一份录屏。[解码结果](log/playback-R18.json)包含尺寸、帧数、时长与音频测量。两份 MP4 各解码 720 帧，用 160 × 90 亮度图比对，各得 720 个不同摘要。另以脚本模拟了互动预演的五次选镜与 720 个时间轴位置、离线审片页的选镜及切图操作。未在实际手机上验证播放。

抽查六个时间点，雪路回望、供桌行礼与龙壁前的抬头都能在录屏里看到。仰拍镜头里仍有飞鹤掠过佛像轮廓的瞬间，简化后的台阶、远檐和香案边缘较硬。近景人物的耳侧、眼口与衣领是本阶段的主要局限，见[审片记录](审片记录.md)。
