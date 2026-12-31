# GMK Analog Dreams · 来源与许可

## 装机依据

本套由 DYAD 薄荷绿定稿工程提取，参考 [KTechs 的 DYAD 样机与配列](https://ktechs.store/pages/dyad-tkl-pad)。[薄荷绿装机实拍](https://www.bilibili.com/video/BV1XFg46WEi3/) 提供整机配色、阶梯式大写键和点缀色的依据。数字区上方四幅线稿参照 [Analog Dreams 个性键](https://matrixzj.github.io/docs/gmk-keycaps/Analog-Dreams/) 重绘。Neo80 V2 RAW 紫的日间与夜间定稿使用相同的 87 颗键。另取其底行的 8 颗不同规格键帽。

## 模型与材质

- 从 Blender 4.5 定稿读取各键的局部网格、法线、印花坐标、微纹理坐标和配色。移除整机的 7° 倾角，分别保留主键盘和独立数字区的键位关系。帽形来自 Santiago Castelo 的 Cherry CAD，见 [MIT 许可](Cherry-CAD-MIT.txt)。
- 核对工程内嵌印花图集后，按键面投影范围拆出独立的 SVG。字符采用调整过的 Arial Bold 轮廓，图标按参考重绘。字模、颜色与材质均为外观拟合。模型未复原内部二次注塑结构。
- 采用双色 ABS 外观。UV0 对应印花，UV1 对应周期为 4.8 mm 的细颗粒。帽体与字符使用相同的法线和粗糙度贴图。原工程的随机偏移、程序噪声与双层高光未逐项烘入 GLB。[配方](../3d/finish.json)中的 `peak` 与 `scatter` 保留为 Blender 着色参考。
- 本次导出的 113 颗键帽均已复验，检查了键宽、行剖面、相邻键干涉、嵌入材质和 111 份 SVG 的像素一致性。使用通用工具从清单重建时，顶点合并、法线与微纹理投影可能略有差异。

参考图、品牌、字形和键帽图样的权利归各自权利人。CAD 许可只适用于对应几何。原始照片、字体文件及整机工程未随本套分发。
