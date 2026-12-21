# FBB 几何 · GEOMET 200

根据用户提供的[配列图](originals/FBB几何.png)逐颗整理。[全套 GLB](3d/model/fbb-geometry.glb)含 145 颗独立键帽、23 种行高与帽形组合。每颗键的尺寸、占位、分区、颜色和印花索引见[套件清单](kit.json)。

| 分区 | 颗数 | 顶印 | 前印 | 主要内容 |
| --- | ---: | ---: | ---: | --- |
| 基础 | 87 | 86 | 33 | 灰底红字 Enter、6.25 U 空格、导航区和带方位字母的方向键 |
| 数字区 | 17 | 15 | 11 | 坐标轴方向、定位点、2 U 零和双高加号及回车 |
| 兼容 | 19 | 18 | 3 | 7 U 底排、阶梯 Caps、ISO 回车、短退格、两种竖线键、两种短 Shift、B、0 和 1 U 的 ALT、CTRL、FN |
| 短空格 | 2 | 0 | 0 | 2.25 U 和 2.75 U 凸面 |
| 主题 | 20 | 20 | 8 | 两组 K0 至 K3、花瓣、圆弧、点阵、FBB、蓝底山形标、GEOMET 200 横回车、两对错位条纹 |
| 总计 | 145 | 139 | 55 | 53 颗同时有顶印和前印，2 颗仅有前印，4 颗空格无字 |

## 印花与帽形

- [顶印](2d/art/)的蓝色测量指令、几何图标、红字 ENTER 和白色山形图案均为透明底矢量轮廓。ISO 和 ANSI 两颗蓝色回车分别排版，ISO 下方的三角图形向右避让缺角。原图的 1.25 U、2.25 U 等规格标记只用于核对尺寸。
- [前印](2d/front/)按使用者视角从左向右书写。清单的 `frontArt` 指向独立 SVG，`frontLabel` 记录字符。1 U 画布为 100 × 30，2 U 为 251.19 × 30。数字区 0 对齐左侧 1 U，3、7 的顶面留空。字母区的数字行和反斜杠键采用蓝色双层顶印。
- 配列图的 R4、R3、R2、R1 依次采用库内 Cherry CAD R1 至 R4。F、J 和数字区 5 有定位条。阶梯 Caps、ISO Enter、两颗竖向 2 U 键和四种凸空格分别使用相应帽形。套件展示时，ISO 回车左下方的竖线键向左留出 0.25 U，避免两个矩形选区重叠。

原图标注 1.7 mm PBT 和热升华。壁厚按标称值记录，[表面参数](3d/finish.json)、颜色与 Cherry 外形均为视觉拟合。配列图只有 1000 × 1332 像素，缺少近照和实物测量。字体、Q 右上角的 RQ、引号键的 ICS ↔ PCS、数字区坐标正负号和细小图案按可辨轮廓重绘，细节可能有差异。

## 试装与复建

[QK100 Mk2 取键表](qk100-map.json)保留灰色 ESC、红字 ENTER 和 2 U 退格，Fn 采用 1 U 的 FN。100 个轴位各用一颗键，宽高全部匹配。End、Delete、PageUp、PageDown 在装配时沿用原印花并换用目标行高，套件清单保留配列图上的行高。[套件查看配置](presentation.json)另提供蓝色山形标与主题回车的搭配。

在 Windows 安装 Arial、Arial Black 后，从 KeycapPet 项目根目录执行以下命令。`build_kit.py` 用 GDI+ 提取字形轮廓，已导出的 SVG 和 GLB 均可脱离系统字体使用。

```powershell
$kit = 'library/keycaps/FBB-Geometry'
python -B "$kit/build_kit.py"
python -B tools/keycaps/build.py "$kit/kit.json" --paint "$kit/3d/finish.json" --resvg vendor/resvg/resvg.exe --out "$kit/3d/model"
python -B tools/keycaps/verify.py "$kit/3d/model/fbb-geometry.glb" --resvg vendor/resvg/resvg.exe
```
