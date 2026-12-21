# QK60 HE 超淡粉 · C 版线稿重建

[浏览线稿与参考](../../../../../../QK60HE-Linebook/index.html)　[切换三维 A、B、C](../../../../../../QK60HE-Contour.html)　[14 组实拍、B、C 三图对照](../../../../../../QK60HE-BC.html)

[整机 GLB](../../../../../../QK60HE-C.glb)保留静态装配层次、61 键和轴体。按 glTF 以米为单位，毫米制软件导入时注意换算。标准材质无法携带网页上的定制着色器、接触阴影及按键控制。检查磨砂、喷涂、反光和键程时以三维页为准。[STEP](QK60HE-C.step)以毫米为单位，包含本轮 CAD 装配的 41 个实体。其余壳体、透明件、键帽、轴体及部分接头来自 Three.js。槽深、侧孔细节、不可见内腔和部分圆角均为视觉拟合，不可据此加工。

## 从原图到六面

- 素材来自[机主实拍](../../originals/SOURCES.md)、[同型号其他配色](../../originals/REFERENCES-COLORWAYS.md)和[原厂产品图](https://www.qwerty-keys.com.au/collections/shop-by-category/products/qwertykeys-qk60-he-prebuilt-wired-magnetic-keyboard)。原厂银色用于顶面，深灰用于后面和右侧。底面按单一平面配准。前面和左侧保留拍照的透视。底部圆形嵌件在右上方，四颗螺钉在前缘。面对后壁时 USB-C 在画面右侧。
- Nano Banana 3 使用 HIGH、4K，每个投影单独生成。复用上一轮四角俯视和右侧，共补 17 张。[六面](../../../../../../QK60HE-C-Six.jpg)和[局部总览](../../../../../../QK60HE-C-Details.jpg)为阅读增强版。图册保留生成原始线宽。镜像的底面展开坐标统一按底视方向显示。原始视图定义见工作区 work/qk-c/source.json，底平面单应矩阵见 work/qk-c/projection.json，图册的底面与该工作坐标的 Y 轴反向。
- 另从最终装配的深度与法向信息生成 6 张宽 5120 像素的正投影图，适合比较各面真实轮廓。生成式线稿的文字、透明件内反光、虚线或遗漏微槽未被直接转成几何。右侧双孔间距相对横向定位基准仍比参考大约 3.1%，保留原片与线稿差异。

## 结构变更与复核

| 部位 | C 版做法 | 证据与检验 |
| --- | --- | --- |
| 前梁与两前角 | 两端提取斜向笔画，配合相机求交点。中央冠梁独立成件，两侧短孔、长槽和端部重新定位。三件共面并保留真实接缝。 | [前梁特征线](front-audit.svg) · [数值](front-audit.md) · [同机位残差](survey/mesh.md) |
| 两侧 | 由左侧线稿和两张照片反投影斜撑边线，约 31.92°。将旧的重叠网格改为独立的内腹板和外下梁。前端与双孔角件同一分界处避让，中央螺钉开两级孔。 | [提取](fit_side.py) · [边线观测](rail-lines.json) · [构造](rail.py) |
| 后梁、接口、铭牌 | 由两组螺钉反查开孔和插座的偏心。按四槽有效长度约 34.26 mm 和节距约 1.02 mm 切带斜壁的长槽。保留原有外端回转。 | [定位记录](rear-lines.json) · [槽与铭牌](badge.py) · [接口](rearpanel.py) |
| 底面 | 用实拍重描字标 14 处与 4 个端窗。镂空与镜面衬板各自独立，圆形控件含外圈和带凸舌盘面。 | [底面线稿叠图](weight-logo-registration.svg) · [配重对照](weight-proof.svg) · [误差](edge-fit.json) |
| 末端折边 | 旧版装配倾斜后，前后投影跨度约 122.52 mm。调整后框、底盘和脚垫座的外缘，保留后壁内孔基准。两层配合带沿同一个外缘移动。 | [成形](rear-datum.js) · [六面检查](six-face-checks.json) · [接缝与外轮廓](joints.json) |

[四角](../../../../../../QK60HE-C-Corners.jpg)　[俯视检查](../../../../../../QK60HE-C-Top.jpg)　[侧面与内缘](../../../../../../QK60HE-C-Extra.jpg)

- 装配外包长和深为 297.9 × 120.9 mm，来自给定标称尺寸约束。含键帽、脚垫的最大高度约 37.46 mm。实际产品高度仍需独立实测。
- [STEP 回读](audit.json)和[干涉检查](verified.json)覆盖 820 对，其中 54 对包围盒相交，实体布尔求交没有检出重叠体积。CAD 网格 221076 个三角面，未检出反向法线。这些数字不覆盖其余装配网格。
- [右前三件交点](survey/land-after.json)避开倒圆后的顶面共面，3 mm 采样跨距内去除细缝后的局部反坡约 0.0172 mm。[左前](survey/corner-left.json)与[右前](survey/corner-after.json)每侧八区均通过。后角外缝 182 次采样约 0.72 至 0.80 mm。限值沿用本模型此前的检查。
- 同一组图上前梁折点的均方根误差从 2.208 降至 0.896 px，右前斜拍局部仍约差 12 个原片像素。底面左端窗反光较强，最近边缘距离的 90 分位从 16.66 变为 16.72 px，未得到改善。字标和端窗合计的中位数由 2.615 变为 1.000 px，采用 14 px/mm 校正图。

## 本地复测

从工作区根目录运行。环境与 [B 版](../hybrid/README.md) 一致。几何参数已经保存在该目录，重建不需要重新调用生成接口。

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHONPATH=(Resolve-Path work/qk-hybrid/deps).Path
$env:PYTHONUTF8='1'
$p='outputs/KeycapPet/library/keyboards/QK60HE/3d/contour'
& $qkPython -B "$p/export.py"
if ($LASTEXITCODE) {throw 'export failed'}
& $qkPython -B "$p/verify.py"
if ($LASTEXITCODE) {throw 'verification failed'}
& $qkPython -B outputs/KeycapPet/src/three/build.py --entry '../../library/keyboards/QK60HE/3d/contour/inspect.js' --output work/qk-c/c.html --esbuild $qkEsbuild --inspect
node "$p/../review/check-joins.cjs" work/qk-c/c.html
node "$p/survey/land-check.cjs" work/qk-c/c.html work/qk-c/land.json
foreach ($side in 'right','left') {
    node "$p/survey/corner-check.cjs" work/qk-c/c.html "work/qk-c/$side.json" $side
}
& ./work/qk-c/projections/build.ps1
& $qkPython -B work/qk-c/book.py
node work/qk-c/check-book.cjs
node "$p/test-release.cjs"
```

发布完整三维页时去掉 --inspect 并输出至 outputs/QK60HE-Contour.html。最后一行测试已发布的页面。A、B 两份原预览的校验值固定，切换后用相同机位的渲染区逐像素复查。