# FBB 法语 · FBB FRENCH

根据用户提供的 [1200 × 1200 配列图](originals/FBB法语.png)复原。原图署名 FBB，版权标记为 XXKEYCAPS。[整套模型](3d/model/fbb-french.glb)按[逐键清单](kit.json)保留 147 颗独立键帽，共 23 种行高与帽形组合。每颗都有一份[透明底 SVG 顶面印花](2d/art/)。

| 分区 | 颗数 | 内容 |
| --- | ---: | --- |
| 基础 | 87 | 红底 Échap、深蓝横回车、英法双语修饰键、蓝红百合、6.25 U 空格 |
| 数字区 | 17 | 蓝字导航、红色方向箭头、2 U 零、双高加号和回车 |
| 兼容 | 27 | 7 U 底排、两种行高的竖线键、短退格、ISO 回车、阶梯大写锁定、两颗短 Shift、备用 B 和 0、七颗导航键、灰色横回车及 1 U 的 Alt、Ctrl、菜单键 |
| 短空格 | 2 | 2.25 U 红字、2.75 U 蓝字 |
| 主题 | 14 | 三颗百合、三颗樱桃、笑脸键帽、FBB、埃菲尔铁塔、红酒、两对企鹅 |

## 印花与外形

- 原图的字母顺序为 QWERTY。主字在左，上蓝下红两层副刻在右。[字形脚本](legends.py)分别记录连字、重音、引号、箭头及带虚圈的组合附标。清单在 `sublegends` 中保存对应的蓝、红字符。
- 6.25 U 和 7 U 空格左侧印红色 “Espace fine insécable”，右侧印蓝色 “Espace insécable”。拆分空格各保留一组文字和符号。原图裙边的宽度标记只用于确定尺寸。
- [图案脚本](emblems.py)分别绘制百合、樱桃、笑脸、FBB 字标、铁塔、酒瓶与酒杯、企鹅及菜单。两对企鹅各保留左右独立 ID。ISO 回车下方的箭头向右避开缺角，清单内与左侧竖线键间留 0.25 U，防止矩形选区相交。
- 配列图 R4、R3、R2、R1 依次使用库内 Cherry CAD R1 至 R4。F、J、数字区 5 带定位条。四颗空格用凸面，阶梯大写锁定、ISO 回车及两种双高键单独选形。

原图未标注材质、印刷工艺或壁厚。模型采用[哑光 PBT 热升华外观](3d/finish.json)，行剖面、颜色和表面颗粒均为视觉拟合。小字在原图中仅数像素高，S、F、G 的引号、L 的划线、数字行的虚圈附标与企鹅细线等按可辨轮廓绘制。引号键下方的红色副刻按原图保留为 ö，与分号键相同。

## QK100 Mk2 试装

[取键表](qk100-map.json)保留主图红色 Échap、蓝色回车与左右百合，Fn 选用 1 U 菜单键。100 个轴位各用一颗键，宽高全部匹配。Delete、PageUp、PageDown 分别取 R4、R3、R2 的增补键。顶排 End 沿用原图 R3 的 “Fin / End” 印花，装配时采用目标 R4 高度。原套件只含 R3 与 R1 两种 End。[套件查看配置](presentation.json)另提供樱桃与百合搭配。

## 复建

从 KeycapPet 项目根目录运行。清单生成使用 Windows GDI+、Arial 与 Segoe UI Semibold 提取轮廓。生成后的 SVG 与 GLB 均可脱离系统字体显示。

```powershell
$kit = 'library/keycaps/FBB-French'
python -B "$kit/build_kit.py"
python -B tools/keycaps/build.py "$kit/kit.json" --paint "$kit/3d/finish.json" --resvg vendor/resvg/resvg.exe --out "$kit/3d/model"
python -B tools/keycaps/verify.py "$kit/3d/model/fbb-french.glb" --resvg vendor/resvg/resvg.exe
```
