# 云阙 · 从雪寺到天宫

Blender 5.3 三维场景制作档案，2026 年 12 月 13 日。雪中山门与供案沿山势向上，经过礼佛坪和九孔桥，抵达六重殿、苍龙照壁与云上坐佛。两个阶段的文件放在同一项目目录，保留跨目录相对引用。

**推荐打开 [天宫精修工程](HeavenlyCourt/云阙_天宫精修.blend)**。工程默认显示第 621 帧。第 432 帧看盘龙与香道，第 192 帧看崖楼。用 [原片和天宫静帧对照页](HeavenlyCourt/天宫对照.html) 查平面图、相机与各集合的位置，下载后在浏览器中打开。

![精修版云上金身的第 621 帧](HeavenlyCourt/review/Refined/F0621.png)

## 存档状态

工程设置为 30 秒、1920 × 1080、24 fps、720 帧、Cycles、AgX。两次简模预演、六轮独立盲审、17 张精模静帧均保留。最终复审认可奇幻建筑气势，未通过照片级实拍门槛，按委托约定没有启动高清成片渲染。原片、两份低清预演和环境声草案分别保存。

| 查找内容 | 入口 |
|---|---|
| 对话、用户决策与交付 | [历史对话](docs/历史对话.md) · [JSON 时间线](docs/对话记录.json) · [独立盲审原文](docs/独立盲审原文.md) |
| 技术与方法 | [制作方法与参数](docs/技术与方法论.md) · [复现与核验步骤](docs/复现与核验.md) · [完整清单](docs/文件清单.tsv) |
| 原片与分析 | [委托原片](<source/twitter_南宫远(@nangongyuan)_20261103-051900_2117486680303079607_video.mp4>) · [全片概览](reference/overview.jpg) · [场景选帧](reference/places.jpg) · [天宫段 18 帧](HeavenlyCourt/reference/vision.jpg) |
| 雪寺 | [原工程说明](雪寺说明.md) · [预演](preview/Blocking.mp4) · [四轮审片](review/对照审片.html) · [逐轮修订](review/盲审记录.md) |
| 天宫 | [预演](HeavenlyCourt/preview/HeavenlyCourt_Blocking.mp4) · [五镜头检查图](HeavenlyCourt/preview/check.jpg) · [制作与复审](HeavenlyCourt/制作与盲审.md) |
| 原始素材与工具 | [来源记录](assets/来源.md) · [模型、贴图与环境光](assets/) · [雪寺脚本](production/) · [天宫初版](HeavenlyCourt/production/) · [精修脚本](HeavenlyCourt/production/second/) |
| 声音 | [山风与钟声 WAV](production/山风与钟声.wav) · [合成算法](production/sound.py) |

## 八份工程的关系

| 工程 | 作用 |
|---|---|
| [雪寺简模](preview/Layout.blend) | 四段机位的空间预演 |
| [雪寺 R3](Snowbound.blend) | 初稿后第二次修改的保留文件。R1、R2 保留构建代码、日志和静帧 |
| [雪寺 R4](Snowbound_R4.blend) | 另存的第三次修改，后续两版天宫的基础工程 |
| [天宫简模](HeavenlyCourt/preview/Layout.blend) | 上院体块和镜位 |
| [天宫调整运镜](HeavenlyCourt/preview/HallStudy.blend) | 调整末镜的焦距和仰角 |
| [天宫初版](HeavenlyCourt/云阙_HeavenlyCourt.blend) | 三张天宫首组审片的来源 |
| [构建中间稿](HeavenlyCourt/production/partial-study.blend) | 只完成部分修改，保留过程记录，未作为复审依据 |
| [天宫精修](HeavenlyCourt/云阙_天宫精修.blend) | 最新可编辑版本，两张精修复审图来自此文件 |

## 获取完整文件

八份工程使用 Git LFS。使用已安装 Git LFS 的 Git 客户端克隆，避免只取得指针。仓库转私有后，下载者还需拥有读取权限。

```sh
git lfs install
git clone --depth 1 --single-branch --branch main https://github.com/HSUCHING/Scenario.git Scenario-Yunque
cd Scenario-Yunque
git lfs pull --include="Yunque-Heavenly-Court/**"
cd Yunque-Heavenly-Court
shasum -a 256 -c SHA256SUMS
```

工程打开无需重跑构建脚本。原片与截帧为用户提供的创作参考，未为它们另行授予再利用许可。馆藏扫描、Poly Haven 素材和历史制作环境见[来源说明](assets/来源.md)。
