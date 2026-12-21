# DP104 原版机壳

本目录生成魔方灰、暖暖银、波波蓝三种阳极方案共用的机壳。键帽、定位板、显示器、Esc 灯饰和导航区栅格由上一级装配。外观复刻用于屏幕展示，未验证装配公差及内部机构。

## 参考与坐标

- [产品规格图 s14](https://berserkeys.com.au/wp-content/uploads/2025/12/Ticktype-DP104-Full-Size-Silent-Mechanical-Keyboard-Details-Specification.webp) 提供 437.58 × 138.10 mm、前高 19.60 mm 和 6° 倾角。用同图顶视和后视校核开孔及后部接口。图中为系列共用结构。
- [底板 s3](https://berserkeys.com.au/wp-content/uploads/2025/12/Ticktype-DP104-Full-Size-Silent-Mechanical-Keyboard-Details-Backplate.webp) 用于确定底部轮廓、点阵、字符与脚垫位置。[产品图集](https://berserkeys.com.au/product/dp104-silent-mechanical-keyboard/) 中 s18、s22 和[独立实拍](https://www.vgover.com/news/224721) 用于判断后背折角、机身夹层与拨杆。
- 本地 `../../originals` 下的 16.png、17.png、05.png 分别提供灰、银、蓝上下壳与配重的色彩关系。颜色受原片光源影响。小字、商标折点、面宽、凹槽深度和倒角为近似值。
- 调用 `buildCase(T, root, cfg, color)`，其中 `color` 取 `grey`、`silver` 或 `blue`。局部单位 mm。X 向右，Y 向上，Z 向用户。上框顶面 Y=0，轴线穿过上盖中心。按 `layout.json` 生成十个开孔，底壳和脚垫已补偿倾角。父级绕 X 旋转正 6° 并乘 0.001 转米。

## 构造与复核

顶框使用连续圆角截面、0.48 mm 外缘收边、0.205 mm 孔沿倒角和贯穿孔。侧壁两道内收曲线随倾斜底部变化，每侧有两排各九个凹点。后部的接口切口跨过折角，包含金属边、舌片和触点。后拨杆、标识和倾斜载板分开建模。底部配重内置 DP104 字样、符号、凹点和不同反射率的凹面，四个橡胶脚垫各有凹心。图案均由几何曲线生成。

早期版本曾有后载板轮廓反向、后角缺面和前角水平承接面缺失。修复时保留旧视角作对照。v4 后视出现 1,598 个封闭漏点，v5 左右前角分别为 817、778 个。v7 每色 13 个机壳视角的材质分区图均测得 0 个封闭漏点。检测基于背景连通分量，只能定位视角可见且与外部背景隔开的孔隙，需配合法线、分色和实拍对照。

- `mesh-audit.json` 记录源网格坐标与索引摘要、面方向、法线和脚垫接地情况。
- `roundtrip.json` 记录导出的 GLB 快照、实模顶点与索引摘要、原片摘要和回读检查。每份机壳 39 个网格、42,017 个三角形。三种几何摘要一致。所有视角使用相同的机壳坐标系，移除键帽与灯屏以单独检查外壳。
- s14 顶视按横纵外包框独立配准。6 组常规开孔（3 组 F 区、右上三键区、主键区和数字区）的 24 条孔内缘平均偏差 0.76 px，最大 1.97 px。Esc、倒 T、显示和导航区的特殊孔另作图面对照。记录中也保留了以倒角外边与孔内缘比较时的 2.35 px 偏差，以及首次人工估计拨孔位置的 1.13 px 偏差。改用后视三行黑色边缘中点，拨孔和接口的水平中线最大偏差为 0.73 px。上述结果均指 s14 原始栅格的像素。
- `work/series/body/Review.png` 为本地参考对照板。底板原片与回读图使用不同灯光，适合核对分区、比例和标识。

## 本地重跑

需 Node.js 22 或更新版本、Three.js、esbuild、playwright-core、sharp、@napi-rs/canvas、Python、NumPy、OpenCV。将 NODE_PATH 指向依赖目录，KEYCAPPET_BROWSER 指向 Chrome，ESBUILD 可指定本地可执行文件。仓库根目录下执行以下 PowerShell 命令，先生成整机 GLB 再回读。若替换整机材质或键帽，整份 GLB 的 SHA 会随之变化。

```powershell
$src = 'outputs/KeycapPet/library/keyboards/DP104/3d/case'
$proof = 'work/series/body'
$models = 'work/series/dp'
node "$src/audit.cjs" "$src/mesh-audit.json"
foreach ($colour in @('grey', 'silver', 'blue')) {
    node "$src/probe.cjs" "$proof/review-$colour" $colour "$models/$colour.glb"
}
python -B "$src/verify.py" $proof $models
node "$src/evidence.cjs" $proof $models
```
