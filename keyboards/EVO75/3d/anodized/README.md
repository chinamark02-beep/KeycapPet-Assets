# EVO75 原款阳极外观套装

[Qwertykeys 型号与规格](https://www.qwertykeys.com/products/evo75)列出的原款阳极六色共用 323.35 × 143.42 mm、8° 的外壳与 80 键 ANSI 键区。[原厂正反图索引](../../originals/anodized/sources.json)的文件路径以 originals 为起点。喷涂色与 EVO75S 分开管理。

| 文件名 | 配色 | 原配分区 |
|---|---|---|
| basalt.glb | Basalt Grey 阳极灰 | 56 颗灰、23 颗炭黑、1 颗红 Esc，红色灯窗盖板和模式键 |
| tyrian.glb | Tyrian 阳极紫 | 36 颗淡紫、22 颗丁香白、20 颗深紫，Esc 和 Enter 为莓粉 |
| ice.glb | Ice Blue 冰蓝 | 58 颗雾蓝、18 颗奶油白，Esc、Delete、Enter 与空格为浅粉 |
| light.glb | First Light 暖银 | 59 颗瓷白、16 颗燕麦灰，Esc 与四颗方向键为奶茶色 |
| sage.glb | Light Sage 浅绿 | 主键区由深到浅 38、11、24 颗，Esc、Delete、Enter 和方向键共 7 颗米白，金色灯窗 |
| gold.glb | Sand Gold 砂金 | 59 颗瓷白、15 颗可可棕，Esc、Enter 与四颗方向键为金棕 |

灰、紫分别读取 [grey04](../grey04/README.md) 和 finish02 的原装 GLB。其他四款经同一版 CAD 和键帽矢量轮廓重新装配材质。壳体、底部、带孔盖板、星芒、拨钮、铭牌、按键印花、配重反射色分开处理。坐标、网格、共 80 颗键帽和 80 个独立轴芯组沿用原版。导出单位为米。最外层变换已包含毫米换算和 8° 倾角。逐键动画按键帽的本地 Z 轴下移 3.35 mm，同步同键码的 slider 组。轴体、键帽字形与装配的依据见[原款测量记录](../../MEASUREMENTS.md)。

## 复核边界

原图只用于轮廓和颜色判断。可核对各键色块、键字位置和饰件配色，无法从单张商业图反推真实色卡与喷砂参数。配重上的字标仍采用表面纹理，实际材质反射受灯位与环境影响。视觉化采用原有哑光聚合物材质与矢量表面印花，未做独立树脂或热升华层的物理仿真。

[对齐预览](review.png)从上到下与表格顺序相同。左列原厂图、右列三维工程复核视图。该图只用于几何和分色检查。正式摄影灯光和视角在整套交付工程统一设定。用 13 个参考点求共同的针孔相机，另取模式键、PageUp、F12、A 和方向上键的 5 个点复测。990 像素宽图上的平均留出偏差约 4.15 像素，误差同时包含估计投影、点位读取和已有模型差异。

[逐色回读](verification.json)独立解析每份 GLB 的网格、变换、位置、索引、法线、UV、嵌入图像与材质。逐键用独立登记的分区规则查变化。按覆盖程度核对各键印花与原版字形，半覆盖二值化在砂金的 7 颗键上出现低于 98% 的重合率。复查均为抗锯齿边界的量化差，保留了每项失败值并额外验证所有像素的连续覆盖与最大变化。物理校色或加工精度不在此检查内。

[抽样结果](calibration.json)为诊断机位中的平均每通道绝对差，取值 0–255。键区取 80 个按键表面各一块 9 × 9 像素区域的中位数，前梁取 4 个位置的 5 × 5 像素区域中位数。对照[抽样值](patches.json)时需考虑前梁高反射面。更换灯光后的键面差值由 15.9–28.8 降至 7.1–10.5。该机位各色前梁仍有偏亮，尤其是原版紫壳，在本组光线下比原厂斜视图明亮。保留此前紫色模型的底色以支持旧版对照。

## 重建与复拍

在本目录运行。依赖项目 Python、NumPy、Pillow、SciPy、Node、esbuild、Three.js、sharp、playwright-core、Chrome，原有 02 紫和 04 灰整机 GLB、EVO75-Tyrian 的 2d/art 及项目 vendor/resvg。保持 3d/model 和旧版 GLB 不变。

~~~powershell
$root=(Resolve-Path "../../../../../../..").Path
$deps="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies"
$env:NODE_PATH="$root/work/qk60he/deps/node_modules;$deps/node/node_modules"
$env:KEYCAPPET_BROWSER="C:/Program Files/Google/Chrome/Application/chrome.exe"
$env:PYTHONPATH="$root/work/qk-hybrid/deps"
$env:PYTHONUTF8=1
$py="$deps/python/python.exe"
$wd="$root/work/series/evo"
node series.cjs $wd
& $py -B register.py $wd
node check.cjs $wd ice basalt light sage tyrian gold
node review.cjs $wd
& $py -B audit.py $wd
~~~

work/series/evo 下的 pilot 保留初版灯位，dimmer 与 testB 保留两轮校光，reject-depth.png 记录首次使用过宽裁切区间时点阵和键面闪烁的失败图。独立镜头的裁切区间已收至 4200–5850 mm。正式交互镜头沿用项目统一机位。
