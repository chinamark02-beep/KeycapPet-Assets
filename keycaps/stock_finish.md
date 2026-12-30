# 原配键帽材质与复建

每套的 `3d/model/<目录名小写>.glb` 含完整装机配列和独立可取出的键帽。共 13 套、1,167 颗。导出的顶面字样、侧壁颜色和形体来自原装配。已有桌宠行程图集与安装包保持原状。

| 套装 | 实物与商品图对照 | 材质处理 |
| --- | --- | --- |
| DP104 [蓝](DP104-Blue/3d/model/dp104-blue.glb) · [灰](DP104-Grey/3d/model/dp104-grey.glb) · [银](DP104-Silver/3d/model/dp104-silver.glb) | [浅色键](../keyboards/DP104/originals/s27.jpg) · [灰色斜视](../keyboards/DP104/originals/s17.jpg) · [数字区近景](../keyboards/DP104/originals/s19.jpg) | 按原配 PBT 的宽亮带和窄肩缘反光拟合。保留点阵、纯色空格与双色图案。 |
| EVO75 [砂金](EVO75-Gold/3d/model/evo75-gold.glb) · [冰蓝](EVO75-Ice/3d/model/evo75-ice.glb) · [暖银](EVO75-Light/3d/model/evo75-light.glb) · [浅绿](EVO75-Sage/3d/model/evo75-sage.glb) | [砂金](../keyboards/EVO75/originals/anodized/gold.png) · [冰蓝](../keyboards/EVO75/originals/anodized/ice.png) · [暖银](../keyboards/EVO75/originals/anodized/light.png) · [浅绿](../keyboards/EVO75/originals/anodized/sage.png) | 沿用同系列热升华 PBT 工艺。顶面与字样共享磨砂起伏，浅色帽裙保留柔和反射。 |
| QK100 Mk2 [海蓝](QK100MK2-Blue/3d/model/qk100mk2-blue.glb) · [草莓粉](QK100MK2-Pink/3d/model/qk100mk2-pink.glb) · [亮银](QK100MK2-Silver/3d/model/qk100mk2-silver.glb) | [海蓝](../keyboards/QK100MK2/originals/official/11.jpg) · [粉色](../keyboards/QK100MK2/originals/official/12.jpg) · [二色注塑](../keyboards/QK100MK2/originals/official/28.jpg) | ABS 颗粒更细，肩部反光集中。保留双色图案、原有内壁和顶点色。原网页中固定摄影棚的程序高光由 GLB 的法线与粗糙度替代。 |
| [EVO80 机主混搭](EVO80-Owner-Mix/3d/model/evo80-owner-mix.glb) | 机主装机实拍留在本地，参见[机主分区](EVO80-Owner-Mix/)与[螺旋轮廓](EVO80-Owner-Mix/2d/esc-spiral.json) | 33 颗米白哑光 PBT、54 颗带清漆和细闪的金属漆。Esc 的帽体、裙部与凸起螺旋都使用金色导体。 |
| [Kick75 nSA](Kick75-nSA/3d/model/kick75-nsa.glb) | [矮帽近景](Kick75-nSA/originals/keycaps-photo.jpg)与本地机主开灯照 | 收细模具颗粒，避免盖住矮帽宽圆肩和定位条。机主照的 RGB 留给装配灯效。 |
| [NUT65 CU](NUT65-CU-Owner-Set/3d/model/nut65-cu-owner-set.glb) | [机主装机照来源](NUT65-CU-Owner-Set/originals/SOURCES.md) | 按浅蓝键和米色键的低反差反光拟合哑光聚合物。单张照片无法确认树脂型号。 |

原厂商品图可能包含渲染或后期调色。照片用于判断反光范围、颗粒对比与分区。粗糙度、金属度和法线坡度都是外观拟合值，实物树脂和漆膜没有经过仪器测量。

## 材质接口

[材质函数](stock_finish.js)接收已加载图集的键帽对象数组。原模型用毫米，DP104、EVO80、Kick75 和 NUT65 的键帽局部 Y 向上，EVO75 和 QK100 的局部 Z 向上。传入前只选可移动的键帽组，排除轴体与外壳。EVO80 沿用装配的 `userData.finish`。

```js
import {applyStockFinish} from './stock_finish.js';
await assembly.userData.capsReady;
const counts = applyStockFinish(THREE, 'EVO80-Owner-Mix', caps.map(k => k.obj));
```

函数为各键建立独立的 UV1，在长键前壁展开纹理。周期高度场的导数生成切线法线，粗糙度贴图用绿色通道，金属度贴图用蓝色通道。金属漆另有 `KHR_materials_clearcoat`。键帽底色与印花沿用 UV0。实际粗糙度是贴图与材质系数的乘积。

## 复建与检查

在本目录安装或提供 Three.js 0.174、esbuild 命令行、playwright-core 和 Chromium。用 `KEYCAPPET_BROWSER` 指定浏览器路径，`ESBUILD` 可指定命令行程序。DP104 直接读取[原配子库](../keyboards/DP104/3d/caps/)。EVO75 四色使用[库内原整机模型](../keyboards/EVO75/3d/anodized/models/)，可用 `STOCK_EVO75_DIR` 指定其他输入目录。QK100 与其余三套从原始生成器和图集复建。随库的新版 GLB 已内嵌纹理，可以直接使用。

```powershell
npm install --no-save --package-lock=false three@0.174.0 esbuild@0.18.20 playwright-core@1.62.1
$env:KEYCAPPET_BROWSER = "$env:ProgramFiles/Google/Chrome/Application/chrome.exe"
# 写入临时目录以便对比。未设置时会更新库内对应套装。
$env:STOCK_OUTPUT_DIR = "$env:TEMP/KeycapStockModels"
# 指定一个或多个套装。不传套装名时重建全部 13 套。
node stock_finish.cjs EVO80-Owner-Mix Kick75-nSA
# 额外渲染同一机位的原版、新版及反向主光。
$env:STOCK_REVIEW_DIR = "$env:TEMP/KeycapStockReview"
node stock_finish.cjs
```

[导出器](stock_finish_build.js)保存前用 Three.js 回读每一套，逐个检查键码数量、网格索引、位置、法线、UV、变换、贴图通道和印花像素。[对照机位](stock_finish_review.js)每套取四键，EVO80 取 Esc、F1、A 和上方向键，其余取 Esc、A、F 和上方向键。旧版与新版采用同一机位和灯光。第三张仅改变主光方向，便于观察侧壁和肩部反光。

本次导出回读检查覆盖 1,171 个网格、2,893,662 个三角形和 631 张印花图集。网格数包含螺旋凸饰和三根 nSA 定位条。另用 Blender 4.5.9 导入全部 13 套，核对了双 UV、法线和粗糙度连接。39 张对照渲染覆盖各套的样键，未逐键重拍全部角度。
