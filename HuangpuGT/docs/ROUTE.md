# 延安高架路地图数据

[yanan.json](../game/yanan.json) 保存延安高架路双向主线、周边道路与建筑轮廓。地图出自 **© OpenStreetMap contributors**，由 [Geofabrik 上海提取服务](https://download.geofabrik.de/asia/china/shanghai.html) 提供。数据快照为 2026 年 12 月 12 日。

## 许可与署名

地图数据及本项目的衍生数据库 `game/yanan.json` 按 [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。详见 [OpenStreetMap 版权与许可说明](https://www.openstreetmap.org/copyright)。公开使用地图时请保留可见署名及许可链接。公开发布基于该衍生数据库制作的作品时，请按许可向接收者提供机器可读的衍生数据库或所需的完整变更。这个项目随游戏提供 JSON 和[生成脚本](../source/survey.py)。本条款适用于地图数据库，其他独立素材各有其许可。

## 路线与精度

脚本筛选名称为“延安高架路”、道路类型为 trunk 或 motorway 的单行道，按共享的 OSM 节点编号连接。西行从东端两条入口匝道合流处出发，向虹桥方向延伸。东行以东端出口分岔处为终点。两端按地图道路名称截取，双向端点并不完全对齐。沿线包含南北高架路和内环高架路的交叉区域。数据没有延伸到外滩滨江路面。

| 方向 | OSM 分段数 | 原始节点数 | 原始平面长度 | 处理后点数 | 处理后平面长度 | 最大折线偏差 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 西行 | 21 | 180 | 13,585.28 m | 3,397 | 13,580.59 m | 1.18 m |
| 东行 | 16 | 205 | 13,618.89 m | 3,406 | 13,613.78 m | 1.24 m |

原点为西行起点，WGS84 经度 121.4836270°、纬度 31.2336483°。采用 WGS84 椭球方位等距投影，坐标为 `[x,z]`，x 朝东、z 朝南，单位米。主线沿原始折线按约 4 米等距采样，再以标准差 3.5 个采样间隔的对称高斯核平滑，固定首尾，坐标保留三位小数。脚本校验节点连通、步距、分段顺序、双向互不相交和各自无自交。最大折线偏差取处理前后折线的离散 Hausdorff 距离，仅描述处理误差。OSM 精度和完整性随地点而异。没有实测桥面标高、坡度、车道宽度或逐栋准确高度，不能用于导航或工程测量。

## JSON 字段

- `west` 与 `east` 分别按行驶顺序存放两条单向道路中心线。
- `west_segments` 与 `east_segments` 记录 OSM 道路分段，`start` 与 `end` 是最近采样点的零基索引，相邻段共用端点。西行索引 581 到 953 缺车道数据。
- `roads` 包含距两条主线任一条 250 米内的 944 段道路，含立交、匝道和地面道路。道路按缓冲区切分，同一 OSM 编号可能出现多次。`p` 是折线坐标。仅选用脚本所列道路类型，支路没有组成完整的导航网络。
- 道路共用字段含 OSM way 编号 `id`、名称 `name`、道路类别 `type`、车道数 `lanes`、相对层级 `layer`、桥梁 `bridge` 和隧道 `tunnel`。车道数缺失为 0。层级缺失按 0 记录，不能直接换算为标高。
- `buildings` 收录与 500 米缓冲区相交、面积至少 10 平方米的 4,073 个有效闭合建筑轮廓，未拼接多段关系或扣除内院。`p` 为不重复终点的外环，`id`、`name`、`type` 分别代表 OSM way 编号、名称、building 标签。`h` 为米制高度，`levels` 为建筑层数，缺失或格式无法解析时填 0。28 个轮廓有高度，583 个有层数。

## 重新提取

在项目根目录使用 Python 3.12 执行。脚本会检查快照 SHA-256，成功后覆盖 `game/yanan.json`。Geofabrik 可能轮换旧快照，较新的提取文件需要重新核对哈希值、道路端点与统计。

```bash
mkdir -p tools/survey
curl -fL https://download.geofabrik.de/asia/china/shanghai/shanghai-261212.osm.pbf -o tools/survey/shanghai.pbf
python3 -m pip install --target tools/survey/python osmium==4.4.0 pyproj==3.8.0 shapely==2.2.0 numpy==2.5.5
PYTHONPATH=tools/survey/python python3 source/survey.py
```
