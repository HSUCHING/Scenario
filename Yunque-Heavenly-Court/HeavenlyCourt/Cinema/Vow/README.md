# 云阙 · 渡愿

[改动与独立盲审](审片记录.md)　·　[前作晓霁](../Dawn/README.md)

在原有四位拾级与过栈行人、两位提灯者和三位礼佛者之外，加入岑和衡两位成年主角。由供案前的一炷香连接雪寺与天宫。每一版均可单独打开，工程内有全部布景、人物与贴图。在 Blender 5.3.1 按 Shift + 左方向键回到片头，空格预览。第 1、121、265、361、529 帧切镜。1920 × 1080，24 帧/秒，720 帧。盲审通过前不制作高清成片。

## 角色与授权

- 集合 74、75 内各有 163 根骨骼，角色身高按 1.684 米与 1.821 米制作。形体保留完整拓扑，遮罩隐藏衣内皮肤，手部藏于袖中。眉、髻、垂发、步摇、交领、袖褶、腰带与披氅为实体网格。角色使用原创造型，未复制真人容貌。
- [MakeHuman](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data) 的 hm08 网格、形变目标、眼、骨架和权重来自该项目的 CC0 数据。按目标混合重算关节，并转为 Blender 的米制坐标和蒙皮。眼睑、眉、唇与视线分别控制。脸部使用次表面散射与局部微凹凸。
- [素材清单与哈希](assets/source.json)列出上游原始路径。肤色来自 MakeHuman Community 的 [CC0 包一](https://static.makehumancommunity.org/assets/assetpacks/skins01.html) 与 [CC0 包二](https://static.makehumancommunity.org/assets/assetpacks/skins02.html)，作者为 OnlyTheGhosts、Mindfront 和 Toigo。沿用的建筑、环境与片源见[历史说明](../README.md)。

## 工程与复现

母版为提交 `8993e4f9ee17a48817c3842439f94b1f05923849` 下的 `Dawn/云阙_晓霁_R15.blend`，SHA-256 为 `ab38deb5900a84e5b9a42568cedfda9d31bd5c38edbc7010c18b42ab50c48d72`。先用 Git LFS 拉取整个项目。在独立副本的 HeavenlyCourt/Cinema 目录按[环境说明](../技术与复现.md)准备 Blender 5.3.1、同版 bpy 与 NumPy。先核对 SHA256SUMS，再移走副本内待重建的同名工程和相应 review 子目录。构建器拒绝覆盖，按版本号从母版累计应用改动。内部时间与 ID 可导致重新生成的文件哈希变化。审片脚本会跳过已有且首尾、尺寸正常的 PNG。

```bash
set -e
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c SHA256SUMS
r=17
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
