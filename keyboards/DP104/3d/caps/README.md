# DP104 三种阳极套件的原配键帽

采用 104 键美式英文装配，每款 103 个独立印花加 1 根素面空格。备用键、Mac 替换键和韩文地区版均未装机。此目录为 DP104 专用的原配键帽子库，装回整机由 [index.js](index.js) 和[机身配列](../layout.json)控制。

| 对照 | 分色与印花 | 键帽独立模型 |
| --- | --- | --- |
| [魔方灰](../../originals/16.png) | 中灰底、深灰功能区、双色点阵、四颗红橙黄数字区符号键、蓝色数字回车。主回车的 i 用红点。 | [灰](3d/model/DP104-grey-caps.glb) |
| [暖暖银](../../originals/17.png) | 左边一列连同反引号、四颗方向与数字区顶排使用灰褐色。焦糖色装在 Esc 和两颗回车。 | [银](3d/model/DP104-silver-caps.glb) |
| [波波蓝](../../originals/05.png) | F5 到 F8、左侧修饰键、数字区顶排与方向键使用浅蓝。两颗回车、Esc 和空格为浅粉。 | [蓝](3d/model/DP104-blue-caps.glb) |

[图片来源与摘要](../../originals/index.json)包含原厂发布图和不同机位的辅助资料。用 [17 号斜视图](../../originals/s17.jpg)、[25 号斜视图](../../originals/s25.jpg)、[27 号斜视图](../../originals/s27.jpg)、[数字区近景](../../originals/s19.jpg)及来源索引中的字形近景 `s6.jpg`（仅本地留存）复核三套实装关系。05、16、17 号方图中 Esc、F1、F4、F8、F12、Pause、主回车、数字区四角等键面中心用作定位参考。[样点表](samples.json)逐键记下映射后 55×55 像素方块的 RGB 通道中值。字迹和反光会落入样区，故仅用于判断分区、相邻差异和色相。单应映射只是采样辅助，不能作物理尺寸依据。

## 构造

- [清单](manifest.json)使用 X 向右、Z 朝向使用者、Y 向上的未倾斜上盖坐标。单位毫米，1U 为 19.05 mm。独立 GLB 导出根节点以 0.001 缩放至米。每颗帽体保留 Key. 加物理键码的可移动分组。
- 行序从后向前为 4、4、3、2、1、1。复用项目 [Cherry CAD](../../../../../src/three/ancore/geometry.js) 的 16 种原始网格，包含 F/J 定位条、凸面 6.25U 空格、两颗独立的数字区竖 2U 模具。顶部投影跟随真实凹面，非打印面采样底色。
- [图形源码](build.cjs)单独勾画圆头英文字母、数字、标点、五点宽矩阵图案与主回车标志。[矢量文件](2d/art)透明底，全部使用图形轮廓，不依赖运行时字体。三组贴图均为纯色与印花，不含灯光。不同工厂的真实模具与字模可能有偏差。
- 模拟细哑光 PBT 的法线颗粒采用独立 UV1，重复尺寸 3.2 mm，粗糙度 0.582。视觉估计来自厂图，未实物测色。试装将帽裙置于上盖表面以下 1.2 mm。

## 复建和验收

在此目录运行以下命令。需要 Node、Three.js、sharp、@napi-rs/canvas、esbuild 和 playwright-core。将 KEYCAPPET_BROWSER 指向 Chromium 或 Chrome，依赖通过项目的 NODE_PATH 或本地模块目录解析。

~~~powershell
node build.cjs
node probe.cjs
node check.cjs
node review.cjs 3d/model
~~~

[几何与图案检查](audit.json)核对配列、CAD 来源、相邻帽裙的二维最小间距、印花边距、SVG 和实际贴图的逐像素一致性。[导出验收](3d/model/export-check.json)另行读取 GLB，逐颗检查嵌入印花方向、内容、UV1 与三款的位置矩阵。检查图只用于确认字形及分区，最终外观请用整机摄影棚版本。

从项目工作区根目录运行整机装配回读。输入文件为 grey.glb、silver.glb 和 blue.glb。检查范围覆盖全部键帽的顶点、索引、法线、双 UV、印花、法线贴图、安装位置和轴心对齐。报告记录被检整机与独立 GLB 的 SHA-256。

~~~powershell
node outputs/KeycapPet/library/keyboards/DP104/3d/caps/fit.cjs work/series/dp work/series/dpcaps/fit.json
~~~

## 打字机位的文字复查

首轮缩到桌宠宽度时，亮色键帽上的功能区和导航键文字过细。第二轮仅改每套 34 颗小号功能文字的笔画，暖暖银和波波蓝从 3.25 调至 4.18，魔方灰从 4.5 调至 5.4。单位为 28 高字框内的矢量单位。重新比对三套贴图，其余每套 70 颗键的定义一致，未调整字母、数字、主回车标志或键位。
