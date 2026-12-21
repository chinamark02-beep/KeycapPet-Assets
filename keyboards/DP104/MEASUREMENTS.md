# Ticktype DP104 · 原款阳极外观复刻

[型号与英文配色](https://www.qwertykeys.com/products/dp104)和[中文实拍与工艺分类](https://www.vgover.com/news/224721)共同确定范围。保留 Mecha Grey 魔方灰、First Light 暖暖银和 Sky Blue 波波蓝。像素白、跳跳粉属于喷涂色，未列入本组。

## 规格与图像依据

- [参考索引](originals/index.json)记录原图来源。[外观尺寸图](originals/s14.jpg)给出 437.58 × 138.10 mm、前高 19.60 mm 和 6° 倾角。按 19.05 mm 键距布置美式 104 键及分区。键帽、开孔和轴心共用 [layout.json](3d/layout.json)。底行 Fn 通过 ContextMenu 键码映射。
- [外壳记录](3d/case/README.md)列出孔沿、分件线、脚垫、后置接口、开关、底板图案的逐项验证。后载板的槽口和前后角收边经过回读修正。13 个固定角度的分色检查仅针对可见外表，不证明内部结构或机械公差。
- [键帽说明](3d/caps/README.md)包含 CAD 来源、分色和丝印检查。魔方灰的数字区顶排为红橙黄渐变，数字区回车为蓝色。暖暖银使用浅褐和焦糖色，波波蓝使用蓝白和粉色。核查 312 颗装配位置和 309 个有图案的键面。
- [面板部件](3d/components.js)根据产品图的 Esc 装饰、导航区、显示面板及栅格安排高差。点阵采用 24 × 8 布局，示意文字固定为 DP104，发光红色取自 s17、s25。原机可交互功能未接入。
- [装配](3d/assembly.js)中的轴芯随键帽沿局部轴向移动，选用 3.5 mm 可视行程。尺寸图未注明的微倒角、侧槽深度、字形、局部标记、颜色和金属反射均由图像估算。内部被遮挡部分为展示用简化结构。

## 重建

先按键帽说明生成各色键帽。在工作区根目录设好 NODE_PATH、KEYCAPPET_BROWSER 和 esbuild，执行下列命令。机壳回读另见外壳记录。

~~~powershell
$src="outputs/KeycapPet/library/keyboards/DP104/3d"
python -B "$src/layout.py"
node "$src/build.cjs" work/series/dp grey silver blue
node "$src/caps/fit.cjs" work/series/dp work/series/dpcaps/fit.json
~~~
