# QK100 Mk2 · KeycapPet 1.11.0

[六套装配](../../assemblies.json)共用 [03 版几何](../edition3/NOTES.md)和轴体。亮银的超新星与天际线使用 [PBT 热升华模型](../pbt06/README.md)。保留[旧版导出器](../runtime/README.md)用于对比。桌宠使用已渲染的五个固定机位，独立 HTML 提供交互预览。

## 相机与布光

[studio.js](studio.js) 沿用 [桌宠取景规则](../../../../../src/three/pet.js)。毫米坐标朝右为 +X，朝后为 +Y，沿面板向上为 +Z。桌面与面板相差 7°，机位与摄影棚一起转换到模型坐标。机距为整机包围盒对角线的 2.1 倍，取八角点的透视投影留出 3.5% 余量。

| 机位 | 投影 | 观察方向 |
| --- | --- | --- |
| top | 正交 | 面板正上方 |
| typing | 透视 | 空格键侧正中，桌面俯角 56° |
| front | 透视 | 右前方，俯角约 29° |
| left | 透视 | [Kick75 基准](../../../../../src/three/left-view.json)，方位角 −31.78°、俯角 49°，横滚 +20° |
| rear | 透视 | 后下方，能看到配重、接口和部分功能行，点阵被遮挡 |

原来的 03 对图相机给每个视角都使用了正交投影。旧键帽着色器在每颗键的局部坐标里重新计算亮带。此版使用 [pet-light.js](../../../../../src/three/pet-light.js) 及 [closeup-light.js](../../../../../src/three/closeup-light.js) 的微距柔光幕、暗旗和三块面积光，增加斜置柔光框和分机位条灯。使用实际表面法线、粗糙度、遮挡和灯位求明暗，保留压光肩部及表面微粒。首轮正面白键过亮，中央与两端近乎同亮。调低环境光并重新设置柔光框后，粉色打字机位 A、H、数字区 6 的无字顶面亮度约为 219、241、219（0–255）。这些数值仅用于当前机位复测。固定模型和相机，将柔光框向右平移 185 mm，H 与数字区 6 的亮度分别变为约 202 和 240。复位后读数恢复。

## 配色

逐键底色、印字、嵌件和配重见 [colors.json](colors.json)。[海蓝](../../originals/official/11.jpg)和[亮银](../../originals/official/05.jpg)以厂商图片为依据，[银色斜拍](../../originals/official/06.jpg)和[底壳](../../originals/official/07.jpg)用于交叉复核。照片带有环境反光，色值是外观估计。两款使用冰蓝声律条。草莓粉保留原配与安可拉的灯两种装配。三款原配共用模型，色表不改变物理键码和行程。

## 重建及核查

在 KeycapPet 仓库根执行。需要 Node、Three.js、esbuild、Playwright、Chromium、Python、NumPy 和 Pillow。设置 NODE_PATH、KEYCAPPET_BROWSER 和 PYTHON。选择新的暂存目录。摄影棚预览与烘焙共用同一个离线文件。

```powershell
$p = "library/keyboards/QK100MK2/3d/perspective"
$t = "artifacts/qk100-studio"
New-Item -ItemType Directory -Force -Path $t | Out-Null
node "$p/build.cjs" "$t/Studio.html"
node "$p/check-light.cjs" $t
node "$p/../hardcourt/build.cjs" "$t/QK100.html" pbt
foreach ($name in @("stock-pink","stock-blue","stock-silver","ancore-light","silver-supernova","silver-skyline")) {
    node "$p/bake.cjs" $name "$t/capture"
    Copy-Item -LiteralPath "$p/../builds/$name/layout.json" -Destination "$t/builds/$name/layout.json"
}
```

按照 [RGB 重建与回归](rgb/README.md)生成灯层。核验暂存目录的各组 baked 文件后备份旧图集，按组整体替换到 ../builds，后下方没有 panel.png。用新的解包目录复核。

```powershell
python tools/build.py --verified-out "$t/verified"
python "$p/verify.py" $t "$t/verified"
node "$p/rgb/sheet.cjs" "$t/verified/KeycapPet.exe" "$t/proofs" "$t/verified/assets/keyboards"
```

[bake.cjs](bake.cjs) 将相机写为 3×4 矩阵。世界点乘矩阵后，前两项各除以第三项得到像素坐标。逐个投影帽体及轴芯的释放和触底顶点，取包围矩形，用真实深度计算遮挡。七档按压共用静止阴影，边缘抗锯齿与实时预览有轻微差异。桌宠彩屏及声律条为静态演示，点阵保留 53 种输入响应。验证脚本会复查相机、共同几何、同色顶面、包内哈希、静止与按压图，并报告原生合成与完整 WebGL 渲染在不透明区域的平均色差。

## 亮银单独材质

原配亮银和银色试装使用 [silver.js](silver.js)。[亮银复核](../silver05/README.md)记录分区反射、亮部控制、七视角复测和原生验证。
