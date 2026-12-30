# 安可拉的灯 · Ancore Light

配列、分行和字样按机主提供的 MONSTERLAB 套件总表「安可拉的灯 (2).png」制作。总表左侧的 R4、R3、R2、R1 分别是数字行、Q 行、A 行和 Shift 行的原厂高度，功能行同为 R4，底排同为 R1。几何调用项目共用原厂高度模型。

| 区域 | 数量 | 可识别特征 |
| --- | ---: | --- |
| 基础配列 | 87 | 酒红方向键、蓝灰 Shift、灰褐 Backspace、蓝灰 F3、灰褐 F4、酒红 F5–F8 |
| 数字区 | 17 | 灰褐 Num 与加号、蓝灰除号与回车、酒红乘号与减号 |
| 兼容键 | 36 | 含第二套七颗底排、阶梯 Caps、ISO 回车、额外 B 和 0、替换 F3/F4 及分行导航键 |
| 独立空格 | 5 | 酒红 2.25u / 2.75u / 3u、浅粉 6.25u / 7u。基础与兼容底排另有酒红长空格 |
| 主题键 | 29 | 四款吊灯、双向灯、台灯、光束、台阶、拱门、剪影、ANSI 与 ISO 主题回车，同款不同宽度和成对重复件分别保留 |

### 漆面颜色

新补的 [MONSTER Lab 商品图](originals/lotus/05.png) 标注 PBT、1.7 mm、Cherry 和 Metallic paint。整套 174 颗均按金属漆底层加透明罩漆处理。沿用原厂高度的 24 种 CAD 几何、印花位置和定位条。图中的 1.7 mm 是厂商标称壁厚，当前外观模型未重建内腔。

[专属配方](3d/model/metallic-lacquer.json) 以浅贝粉为基准，另三色通过 `byColor` 设置。原有清单中的 `olive` 指灰褐色，新近照中的黄调比套件总表弱。下表列出视觉拟合的 sRGB 基色和 glTF 系数。底漆使用 4.7 mm 周期的独立法线和金属粗糙度贴图，细片密集区的反射稍强。罩漆保持平滑，使灯带沿圆角连续移动。

| 色名 | 颗数 | 漆层基色 | 金属度 | 粗糙度 | 罩漆权重 | 罩漆粗糙度 |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 浅贝粉 | 71 | `#e8cbd9` | 0.49 | 0.357 | 0.44 | 0.180 |
| 酒红 | 60 | `#912c42` | 0.63 | 0.335 | 0.56 | 0.170 |
| 蓝灰 | 17 | `#64799c` | 0.57 | 0.362 | 0.48 | 0.190 |
| 灰褐 | 26 | `#a89c99` | 0.52 | 0.379 | 0.43 | 0.200 |

### 近照核对

[五张补图](originals/SOURCES.md) 使用 Lotus 键盘，只用于核对键帽。以下 RGB 读数取自原图左上角为原点的 7 × 7 像素无字区域，各通道分别取中值。棚拍照已包含灯光、白平衡和后期处理，读数只帮助判断颜色关系、亮带宽度和侧壁明暗。

| 位置 | 照片与坐标 (x, y) | R / G / B |
| --- | --- | --- |
| 浅贝粉 F11 | [01](originals/lotus/01.png) (688, 230) | 202 / 180 / 191 |
| 浅贝粉 F11 | [03](originals/lotus/03.png) (451, 405) | 204 / 184 / 195 |
| 酒红反斜杠键面 | [01](originals/lotus/01.png) (697, 563) | 121 / 45 / 55 |
| 酒红反斜杠亮带 | [02](originals/lotus/02.png) (585, 500) | 179 / 85 / 105 |
| 酒红反斜杠前壁 | [02](originals/lotus/02.png) (587, 565) | 79 / 0 / 10 |
| 蓝灰右 Shift | [01](originals/lotus/01.png) (500, 803) | 97 / 116 / 150 |
| 蓝灰左 Shift | [04](originals/lotus/04.png) (623, 847) | 123 / 136 / 179 |
| 灰褐 Print | [01](originals/lotus/01.png) (985, 303) | 163 / 153 / 152 |
| 灰褐 Print | [03](originals/lotus/03.png) (611, 271) | 171 / 160 / 159 |

独立预览的 [87 键装配](presentation.json) 保留主题 Esc、退格、回车、Pause、Home、Delete 和左右 Alt。Lotus 右 Shift 为 1.75u 加单独的拱门键，EVO80 对应位置是整颗 2.75u Shift，拱门图案改用右 Win 位 1.25u 版本。88 键装配在 F13 位置另用 `NovelBlock`，此处属于配列适配。

首批参考图「安可拉的灯 (1)」中 F、J 的键面前缘可见短定位线。数字区仅有总表，数字 5 的表面细节按可见轮廓处理。首批图 (4) 与 (5) 内容完全相同，已去重。小尺寸主题键上亚毫米级笔画与专用字形根据印刷轮廓重绘。

### 重建印花

在本目录运行 `python build_kit.py` 可重建 `kit.json` 和 `2d/art/`。清单的 `artRoot` 指向 `2d`，每颗键的 `art` 从此目录解析。普通键字使用项目已有的 Bitstream Vera Sans Roman 字形轮廓，修饰键上方的小图标、主题图案与主题回车字标由矢量路径绘制。所有印花均为透明底，可以独立编辑或替换。[字形许可](../Kick75-nSA/licenses/Bitstream-Vera.txt) · [可复用模型](3d/model/) · [建模与复验流程](../../../docs/keycap-restoration.md)

3D 烘印和校验时，resvg 通过 `crownStylesheet` 读取[专属印花样式](3d/model/legends.css)。69 颗浅贝粉底深红字键帽的字母笔画加粗约 0.19–0.20 mm，双字符键约 0.18–0.19 mm，F 键约 0.17–0.18 mm。字母向右约 0.3 mm、向下约 0.5 mm，给圆角和高光留出余量。二维 SVG、主题键及其他漆色的印花保持原样。如果修改 `text()` 输出的缩放或平移格式，需同步检查 CSS 中对应的分组选择器。

在仓库根目录重建并核验独立模型时，构建器自动读取 `kit.json` 的 `paintRecipe`。显式传递 `--paint` 会覆盖这份配方。下列第一条命令会重制两套安可拉的底漆贴图，沿用库内贴图时可跳过。当前模型已核对 174 颗键帽、24 种几何和 167 份独立印花。另用 Blender 4.5.9 检查两种灯位下的粉色括号、灰褐退格、蓝灰 Shift 和酒红回车。

```powershell
python tools/keycaps/special_finish.py lacquer
python tools/keycaps/build.py library/keycaps/Ancore-Light/kit.json --out library/keycaps/Ancore-Light/3d/model
python tools/keycaps/verify.py library/keycaps/Ancore-Light/3d/model/ancore-light.glb --resvg vendor/resvg/resvg.exe
```
