# 怪物橡皮管 · The Rainbow Nation 17

按用户提供的[配列图](originals/橡皮管%20%281%29.png)整理完整套件，按[装机照](originals/橡皮管%20%282%29.png)校对字母、副刻、蓝色手势和修饰键。原图标注 Cherry 高度、1.7 mm PBT 和热升华。1.7 mm 记录为产品标称值，三维模型复用库内 Cherry CAD 帽形，内壁、模具和粗糙度未实测。

[全套 GLB](3d/model/monster-rubber-hose.glb) 包含 146 个可单独选取的键帽节点和 24 种帽形。141 枚有[独立 SVG 印花](2d/art/)，另有 5 枚纯色凸空格。按键编号、宽高、位置、工艺和来源见[套件清单](kit.json)。

| 分区 | 数量 | 说明 |
| --- | ---: | --- |
| 基础 | 87 | 含原配浅色 Esc、6.25 U 空格、青蓝回车、杏色 Shift |
| 数字区 | 17 | 青蓝双高加号、粉色双高回车、2 U 零 |
| 兼容 | 25 | 7 U 底排、ISO 回车、阶梯 Caps、导航、不同宽度 Shift、额外的 B 和 0 |
| 图案键 | 14 | 四颗彩色主题键及十颗浅色主题键 |
| 短空格 | 3 | 2.25、2.75、3 U |

图中从上到下 R4、R3、R2、R1 依次映射 Cherry CAD R1 至 R4，F、J、小键盘 5 使用带定位条的帽形。主字和副刻已转曲。装机图中的拳头、向上手势、笑脸参照实拍校正，其余图案按配列图重绘。部分细小符号、圆标内孔和色值由可辨轮廓拟合，具体见[副刻记录](sublegends.md)。[PBT 材质](3d/finish.json)使用独立粗糙度和法线纹理。

## 亮银试装

[QK100 Mk2 取键表](qk100-map.json)采用实拍的蓝色拳头 Esc 和 1 U Fn，保留完整 2 U BackSpace。实拍中的两颗右上角图案键用于拆分退格，本机未使用。实际装配保留 QK100 的 100 个轴心和三处功能面板。End、Delete、PageUp、PageDown 按目标行高虚拟换用同套帽形并保留对应图案，不能由此推断零售套装包含四颗相应行高的备用键。

在本目录运行 python -B build_kit.py 重建逐键清单及印花。随后用 tools/keycaps/build.py 传入 kit.json，--paint 指向 3d/finish.json，--out 指向 3d/model。用 verify.py --resvg 核验源印花。装配步骤见[试装说明](../../keyboards/QK100MK2/3d/hose09/README.md)。
