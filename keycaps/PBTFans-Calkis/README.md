# 可尔必思 · PBTFans CALKIS

依据用户提供的两张套装配列图逐键重绘。originals 下的「可尔必思 (2).png」为主套件，「可尔必思 (1).png」为数字区，分别收录 150 和 25 颗，包含替换键。图片中的页眉、宣传文字和阴影不进入键面。

[整套三维预览](3d/preview.html) · [完整 GLB](3d/model/pbtfans-calkis.glb)

## 装机

QK100 MK2 使用 qk100-map.json 的主配色，100 个键位逐项核对宽度、高度和所在行。End、Delete、PageUp、PageDown 和 1U 的 Fn 使用对应的兼容键。深蓝 31 颗、乳白 67 颗、浅蓝 2 颗，两个 Shift 使用浅蓝。另存的 presentation.json 供键帽库展示备选红色大键与白色方向键。

kit.json 的 chartRow 沿用图片自上而下的 R1、R1、R2、R3、R4、R4，row 沿用库内 4、4、3、2、1、1。ansi.json 记录 104 键的基础坐标。主套件与数字区共用 21 种几何，173 颗印花使用 2d/art 中的矢量路径，6.25U 与 7U 的空格键留白。3d/verification.json 记录本版模型、源图和印花的 SHA-256，以及模型校验和装机统计。

## 还原范围

小号假名、拉丁字形和图标依配列图重绘，颜色为视觉拟合。使用项目的细哑光 PBT 印花材质模拟表面，未核实实物工艺与色卡。替换锁定键的指示窗用印花模拟，未建透光光路。QK100 配图选用常规锁定键。

## 重建

从 outputs/KeycapPet 运行。修改字形时才需要第一条命令，依赖 Windows GDI+、Arial 与 Yu Gothic Medium。现有 SVG 已经转成闭合轮廓，重建 GLB 可以从第二条开始。

~~~powershell
python -B library/keycaps/PBTFans-Calkis/build_kit.py
python -B tools/keycaps/build.py library/keycaps/PBTFans-Calkis/kit.json --paint library/keycaps/PBTFans-Calkis/3d/finish.json --resvg vendor/resvg/resvg.exe --out library/keycaps/PBTFans-Calkis/3d/model
python -B tools/keycaps/verify.py library/keycaps/PBTFans-Calkis/3d/model/pbtfans-calkis.glb --resvg vendor/resvg/resvg.exe
~~~
