# QK60 HE 超淡粉 · B 版复核

[实拍、A、B 同机位对照](../../../../../../QK60HE-Compare.html)　[整机实时预览](../../../../../../QK60HE-Hybrid.html)　[保留版 A](../../../../../../QK60HE-Model-Review.html)　[右前角早期修正前后](../../../../../../QK60HE-Right-Corner.jpg)

## 本轮四角

[实拍与 B 同机位对照](../../../../../../QK60HE-Four-Corners.jpg)　[俯视](../../../../../../QK60HE-Four-Top.jpg)　[补充角度](../../../../../../QK60HE-Four-Extra.jpg)　[前角分件线量取](../../../../../../QK60HE-Front-Joints.svg)　[CAD 投影](../../../../../../QK60HE-B-details.svg)

以坐在键盘前看键面的方向为准。左后为 Esc，右后为退格，左前为 Ctrl，右前为 Fn。面对后壁时左右对调，USB-C 位于后视画面的右侧。两前角修订了翼片短斜线及其与纵缝的交点。后角调整了后梁收边和退格键端的内台阶。前角标点在 1000 × 750 的投影残差由左侧 2.34、右侧 2.90 px 降至 1.33、1.60 px。这些数据参与拟合。Fn 前的折点在 4096 像素宽的原图里仍偏约 12 px。

## 生成图纸的使用范围

[同一提示词与五张参考图的两档对照](../../../../../../QK60HE-Thinking-Check.png)　[五张独立线稿与参考叠图](../../../../../../QK60HE-Trace.html)　[单图深度试验](../../../../../../QK60HE-Depth.jpg)

Nano Banana 3 的 MEDIUM 与 HIGH 各生成一次五视图合页。在 4672 × 3504 原图上，按各自图中 120.9 mm 的长度换算双螺钉中心纵距，分别得到 8.00 和 8.41 mm，图上分别写了 11.2 和 7.5 mm。HIGH 还改变了侧面窗的形状、铭牌的长度和右前分件关系。两张合页均排除在几何输入之外。单次样本不能判断两个档位的总体优劣。

分图试验选用 [Qwertykeys 官方图库](https://www.qwerty-keys.com.au/collections/shop-by-category/products/qwertykeys-qk60-he-prebuilt-wired-magnetic-keyboard)的银色俯视与深色右视素材，每次只画一个局部或一个视角。侧视图以靠前上螺钉与下梁中部螺钉的水平距离为基准。前端双孔中心距占基准的比例从原图的 11.014% 变为线稿的 11.354%，相对偏大约 3.1%，折回原参考尺寸约差 1.16 px，与小图边缘定位的不确定性接近。分图适合检查遗漏和方向，禁止从中直接抄取尺寸。实拍标点和 CAD 投影另存为上方两张矢量图。

## 观察顺序

1. 在对照页打开「右前角 · Fn」，看前梁、双沉孔和三角窗的关系。14 组中的同一行共用机位和裁切。不同照片的白平衡和照明有差别。
2. 在整机预览下拉菜单切到「右前 · 分件线俯视」「右前 · 沿前梁看」「右前 · 侧梁转角」「右前 · 内缘斜面」「右前 · 底边」和「右前 · 沉孔与收边」。保持相机不动切换 A、B。侧光用于找台阶。两个前角都使用同一套装配基准。
3. 切换「仅看 CAD 件」检查本轮重建范围。恢复装配后还能取下 H 键帽并按 H 检查轴心和键帽行程。此处的 A 是最初保留版。右前角单独对比图的左列是恢复三件分界前的 B 版快照。

## 模型和照片

- [实拍来源](../../originals/SOURCES.md)和[其他配色](../../originals/REFERENCES-COLORWAYS.md)分开记录。用同一把超淡粉键盘的 6 张实拍校准相机，另两张后脸和底面保留此前配准。键帽重复、半透，反光随视角移动，本次选可辨认的槽端、切点和螺钉等地标，采用人工标点、针孔相机拟合及多视图三角测量。共用 77 个控制观测，留出 22 个校验观测，另用 43 个观测估计 19 个三维点。没有进行稠密表面重建。[测量、扰动与尺度局限](survey/README.md)
- [Open CASCADE 实体](QK60HE-B.step)包括前墙、左右翼片端部、卷边、双沉孔角件与衬件、左上铭牌和座、后板与接口件、底面镂空配重组件。共 34 个实体。整机还包含 [Three.js 装配](assembly.js)中的过渡面和从 A 版沿用的键帽、轴体等。STEP 只含本轮 CAD 件，无法据此生产整机。
- 导出用 [Open CASCADE 网格化](https://dev.opencascade.org/doc/refman/html/class_b_rep_mesh___incremental_mesh.html)。线性偏差参数 0.012 mm，角偏差参数 0.145 rad。参数控制曲面网格化。实物几何误差受照片、标点及原模型尺度约束。参考 [COLMAP 的多视图重建流程](https://colmap.github.io/tutorial.html)评估了采集要求，本次未运行 COLMAP 或进行工具排名。
- [STEP 回读](audit.json)核对实体数、体积和有效性。[相交与法线复测](verified.json)检查 561 对实体，46 对包围盒相交进入布尔求交，未测到重叠体积。导出 174708 个三角面，未见反向法线。此项不涵盖非 CAD 装配件。
- [最终网格与实拍投影](survey/mesh.md)使用同一组相机重新量取 A 和 B 的可见装配几何。以 1000 × 750 画面为基准，长槽两端弧心均方根误差从 4.900 降到 2.163 px，短孔从 4.257 降到 2.646 px。部分观测参与了拟合。右短孔下沿外端在正面从 0.64 增至 2.06 px。铭牌两端的顶面定位差异很小，底面镜面反光和实拍仍有差异。右前角尖端只有有限实拍视角，无法从这些值推出加工公差。

## 右前角三件交界

[早期放大对比](../../../../../../QK60HE-Right-Corner.jpg)　[实拍和两个版本](../../../../../../QK60HE-Fn.jpg)

Fn 前的翼片与带梯形孔的前梁沿一条折线相接，折线末端向后转约 41.55°，与双沉孔角件的纵缝汇成 Y 形。纵缝绕过外圆角延伸至前壁。[零件构造](cheeks.py)从同一平面和 R2.54 的卷边轮廓出发，沿相同的切割面分开翼片与前梁，两者都止于角件内侧的基准面。三件各有实体边界，接缝两边取 R0.098 的细倒圆。该半径是根据实拍观感选择的建模值。左前角同步镜像。中段与端部用 [实际 CAD 边界顶点](front-joint.js) 连接。

上一版局部相邻点的差值很小，翼片末端却仍在较长一段距离内向下倾斜。新增[三件顶面检查](survey/land-check.cjs)在装配坐标 X 140.5–147.5、Z 52–57.5 的区域，每 0.01 mm 采样一次。测试同时保留包括分件线的原始高度、按零件区分的顶面及跨距为 3 mm 的反坡检查。

| 指标 | [恢复分件前的 B](survey/land-before.json) | [本轮 B](survey/land-after.json) |
|---|---:|---:|
| 避开分件倒圆后的顶面高度范围，mm | 1.62–2.62 | 2.59–2.59 |
| 跨约 0.198 mm 的最大斜向高度差，含分件线，mm | 0.559 | 0.097 |
| 3 mm 横截面去除极窄边缘后的最大局部反坡，mm | 0.104 | 0.018 |

在零件边界内退 0.12 mm 后，三个顶面共 328123 个采样点，读数相同。该检查以共同平面上下 0.01 mm 为限。另查三对零件的交界，要求能在网格上辨认出每一对，且缝处深度在 0.03–0.12 mm 范围内，避免无缝融合或过深。跨距检查以各测点左右 0.10 mm 内的最高点计算，斜缝处仍会读到少量边缘倒圆。三个项目单独判断，不能由低高差推断有正确的分件。所有限值仅服务于此模型。

## 较早的高差反例与本次结果

原[四角检查](../review/check-joins.cjs)在更早的 B 版上通过，但外侧直梁以外、翼片斜边和前墙下沿没有充分采样。[多方向检查](survey/corner-check.cjs)从最终 Three.js 场景读取装配坐标，在 8 个区域分别沿两个方向比较相邻点。步距 0.005 mm，表内为各区两方向最大值中的较大者。侧面和正面记录视线方向的深度差，不能直接解释成实体缝宽。

| 探测区 | 更早的 B 版，mm | 本轮 B，mm |
|---|---:|---:|
| 侧梁外扩平台 | 3.93785 | 0.01204 |
| Fn 内缘 | 0.24450 | 0.06824 |
| 前梁翼片斜边 | 0.57309 | 0.03015 |
| 前脸上圆角 | 3.60562 | 0.02156 |
| 前脸下圆角 | 4.61513 | 0.04219 |
| 外侧面 | 2.50313 | 0.00475 |

此前曾将侧梁前段与双沉孔角件做成连续实体，取消凸舌，解决了外扩处的平台和前脸下沿的断口。本轮沿大窗前端切分侧梁延长件和双沉孔角件，侧面保留一条斜缝，顶面仅轻微倒圆。前梁不再按旧轮廓单独向下收尖。本表对应的反例比上面三件交界的反例早一轮。

筛查阈值取 0.25 mm，针对本机前角原先肉眼可见的数十分之一毫米级突降。缺少覆盖或相邻跳变超过阈值均报错。它会漏掉更小的突变，例如旧 Fn 内缘的 0.2445 mm，仍需查看峰值和低角度反光。此阈值只适用于列出的区域，不可用于通用验收。更早的 B 版在 5 区报错，更新后的左、右两侧无缺样，原有 15 处截面和 5 处间隙项目也通过。放大时分件细线仍可能随像素采样变淡。

[修正前反例](survey/corner-before.json)　[右前复测](survey/corner-after.json)　[左前镜像复测](survey/corner-left.json)　[四角截面和间隙](joints.json)

## 本工作区复现

从工作区根目录运行。Python 环境含 NumPy、Pillow 和 cadquery-ocp-novtk 7.9.3.1.1。Node 使用项目的 Three.js、Playwright、esbuild 以及本机 Chrome。需要重算相机时另行运行 survey/survey.py，保留校准结果后再生成对照。下例会重新导出 B 的模型数据，预览页另存至工作目录。

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHONPATH=(Resolve-Path work/qk-hybrid/deps).Path
$env:PYTHONUTF8='1'
$p='outputs/KeycapPet/library/keyboards/QK60HE/3d/hybrid'
$work='work/qk-hybrid'
& $qkPython -B "$p/export.py"
if ($LASTEXITCODE) { throw 'CAD failed' }
& $qkPython -B "$p/verify.py"
if ($LASTEXITCODE) { throw 'STEP failed' }
& $qkPython outputs/KeycapPet/src/three/build.py --entry '../../library/keyboards/QK60HE/3d/hybrid/inspect.js' --output "$work/b.html" --esbuild $qkEsbuild --inspect
if ($LASTEXITCODE) { throw 'Bundle failed' }
node "$p/../review/check-joins.cjs" "$work/b.html"
if ($LASTEXITCODE) { throw 'Joint checks failed' }
node "$p/survey/land-check.cjs" "$work/b.html" "$work/land.json"
if ($LASTEXITCODE) { throw 'Front corner profile failed' }
foreach ($side in 'right','left') {
    node "$p/survey/corner-check.cjs" "$work/b.html" "$work/$side.json" $side
    if ($LASTEXITCODE) { throw "Corner failed $side" }
}
& $qkPython "$p/frames.py" "$work/compare"
node "$p/../review/capture.cjs" "$work/baseline/debug.html" "$work/compare/A" "$work/compare/manifest.json"
node "$p/../review/capture.cjs" "$work/b.html" "$work/compare/B" "$work/compare/manifest.json"
& $qkPython "$p/compare/build.py" "$work/compare" "$work/Compare.html" "$work/Compare.jpg"
node "$p/test-release.cjs"
```

发布整机页使用相同的构建命令，去掉 `--inspect` 并改用独立输出路径。最后一条命令检查 outputs 下已经发布的三页，包括 A 版文件哈希、14 组图片、版本往返、局部机位、拆帽和 H 键回弹。另见[导出网格的复测命令](survey/mesh.md)。
