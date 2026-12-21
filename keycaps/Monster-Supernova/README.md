# 怪物超新星 · Color 03

用户提供的两张套件图标有 MONSTER LAB DESIGN、POWER VER.1、The First Chapter of Order。按原文件名登记为怪物超新星，材质按用户确认的 PBT 热升华制作。用户指定的 Color 03 使用 [presentation.json](presentation.json) 中的 `mounted` 选键。

| 参考 | 分组 | 颗数 |
| --- | --- | ---: |
| [Base 01](originals/怪物超新星%20%281%29.png) | 主配列 | 87 |
| Base 01 | 数字区 | 17 |
| Base 01 | 兼容与替换，含第二底排的 7 U 空格、ISO 回车及阶梯 Caps | 25 |
| Base 01 | 2.25、2.75、3 U 凸面空格 | 3 |
| [Color 03](originals/怪物超新星%20%282%29.png) | 整套增补，含两枚 Esc | 49 |

完整套件保留 181 个独立键帽节点，其中 176 个配有透明底 [SVG 印花](2d/art/)，5 个空格留白。整理为 24 种 CAD 帽形与尺寸。基础区采用标准物理键码，Color 03 替换件加 `C03` 前缀，原图来源可用 [kit.json](kit.json) 中的 `subkit` 回查。

## 试装取键

每次从 Color 03 选 48 颗，保留另外一枚 Esc 以供替换。

| 位置 | 默认选择 |
| --- | --- |
| Esc | 橙红色，另有米白色 `C03EscapeIvory` |
| F5–F8 | 米白底深字 |
| 数字行 | 浅棕色，含左端波浪符和 BackSpace |
| Q 行 | 深咖啡底橙字，含两枚括号和反斜线 |
| A 行 | 橙红底深字，含 Caps Lock、分号、引号 |
| 方向键 | 橙红色四枚 |
| 其他 | 沿用 Base 01，包括米白色 Z 行和空格、深咖啡色 Tab 与 Shift、粉棕色回车 |

QK100 Mk2 的 1 U Fn 对应第二底排的 `Fn1`。End、Delete、PgUp 和 PgDn 沿用基础图案，装机时按目标键行虚拟换用行剖面。套件中这四颗原件的实际排高保持原状。

## 几何及印花依据

按图中 R4、R3、R2、R1 的标法，分别对应项目中 Cherry R1、R2、R3、R4。使用 19.05 mm 键距、两种纵向 2 U 数字键、ISO 回车、阶梯 Caps 及凸面空格几何。Base 01 的 F、J 和小键盘 5 按图中短横加入定位条和深色横线。Color 03 的 F、J 在图中未见短横，按普通键面拟合。单张俯视配列图无法确认实物模具、定位条高度或印刷工艺参数。

按原图可辨笔画重绘双层符号、箭头、回车、锁、方向与系统键图标。字形由本机 Arial 转成路径，原图中微小图标和字距有近似。长键前壁的 U 宽度标注作为配列规格录入，不计入键面印花。颜色参考无字键面区域，材料参数和色值均为外观拟合。

在 Windows 的本目录运行 `python -B build_kit.py` 可重建清单、印花和试装替换关系。[press.py](press.py) 沿用库内 GDI+ 字形转曲工具。随后按项目 [模型导出与核验说明](../../../docs/keycap-restoration.md) 使用本套装的 PBT 配方构建 [独立 GLB](3d/model/monster-supernova.glb)。
