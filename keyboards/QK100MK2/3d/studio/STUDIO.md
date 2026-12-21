# QK100 Mk2 草莓粉 · 材质与结构 02

[交互版](../../../../../../QK100Mk2-Studio.html) · [官方图与整机](../../../../../../QK100Mk2-Overview.png) · [同角度局部](../../../../../../QK100Mk2-Compare.png) · [六处特写](../../../../../../QK100Mk2-Details.png) · [外观 STEP](QK100Mk2-studio.step) · [初样记录](../../MEASUREMENTS.md)

本版从 01 的布局继续。旧版和原始参考均保留。[参考索引](../../originals/official/sources.json)列出官方资料。所有毫米数均为拟合或演示参数。以键盘正面为基准，向右为 X 正向，向使用者为 Y 负向，顶框上表面为 Z 零点。

| 部位 | 依据及本版分件 |
| --- | --- |
| 声律与音量 | [08](../../originals/official/08.jpg) 的高光影响了早期自动描边，改用手工路径重建连底字标、分割圆标与五道槽。九个灯座与灯罩在下方。触控面为 7 排、共 381 个圆孔，下方有独立暗衬。孔径和节距为估计。 |
| 屏幕、双键及灯光键 | [30](../../originals/official/30.jpg) 的侧向遮挡支持镜片、内沿、发光面分层。凹座内的两枚圆键有各自的座圈和行程孔。Esc 旁有双槽及 41 个小孔，圆键位于低台。 |
| 点阵 | [09](../../originals/official/09.jpg) 和 [25](../../originals/official/25.jpg) 显示横片在不同光源下明暗不同。独立压框、镜面条、十字槽、左侧折片、六条横纹和底部胶囊分开制作。25 枚发光单元上方加了烟色罩片。 |
| 底面与后侧 | [12](../../originals/official/12.jpg) 顺时针旋转观察底部字标及外壳。单独建楔形底部、脚垫、菱纹衬片、银色字形和后拨杆。菱纹由凹凸贴图表现，字形有实体。后部刻字为预览贴图，接口和小件安装位置仍为估算。 |

## 多轮复查

先用官方图取线，在 OpenCascade 中构造外观实体，使用同一份网格输出材质、结构分色和线稿。前三轮修正了高光截断、双键行程孔、底部过平的字标和顶部字形毛刺。随后依官方草莓粉图重新拟合相机，区分喷砂表面、窄亮边、透明盖片和烟色盖片。末轮利用静止状态的上表面高度图做局部遮蔽，敲击阴影单独动态更新。

- [相机记录](fit12.json)按 12.jpg 逆时针旋转后的外框切线拟合。手工对齐原点约 (366,318) px，正交投影约 9.762 px/mm。全图、右部和 Esc 共用同一个方向和尺度。参考图已参与调整，不能作为独立尺寸验收。左下和右上仍有少量投影差。
- [复查摘要](summary.json)中的 diff、layout 和 cameraChanges 分别表示九处中心的变化、布局变更和四组近景的相机变更。a 与 e 统计 1510 × 996 截图内固定矩形 [327,1180) × [243,432) 三通道均大于等于 251 的像素，首轮 61600，末轮 0。此值只用于识别过曝。工作区 work/qk100/studio 保存各轮复拍和针对本轮的 plan.json、verified.json。
- [STEP 回读](check.json)共 138 个有效实体，246 对候选检查无体积重叠。个别实体用于模拟饰面，数量不代表实际物料清单。[独立键行程](travel.json)按 25%、50%、75%、100% 四档对双圆键、胶囊键及灯光键做 45 次局部相交测试。该项不覆盖键帽、轴体和整机内部。
- [运行检查](runtime.json)通过浏览器实际点按两颗圆键、点阵键和灯光键，键入 S，拖动网纹面，核对中央静音与边缘误触。在支持 WebGL 2 的浏览器中可离线运行。后拨杆仅展示，屏幕和音量为本地模拟。

键帽模型、图例、立体印字的表现与遮蔽由 Three.js 生成。STEP 含外壳和外观组件，未包括键帽、真实轴体、内部电子件或精密装配公差。当前键帽下为跟动支柱，字形、烤漆或阳极表面的粗糙度、光源和透光强度均为视觉近似。未生成该机型的安装包。

## 从工作区重现

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHONPATH=(Resolve-Path work/qk-hybrid/deps).Path
$env:PYTHONUTF8='1'
$p='outputs/KeycapPet/library/keyboards/QK100MK2/3d/studio'
$proof='work/qk100/studio/repeat'
& $qkPython -B "$p/layout.py"
& $qkPython -B "$p/export.py"
& $qkPython -B "$p/anchors.py"
& $qkPython -B "$p/travel.py"
node "$p/build.cjs"
node "$p/validate.cjs" "$proof/test"
node "$p/compare.cjs" "$proof/aligned"
$env:QK_STILL='1'
node "$p/capture.cjs" "$proof/clean" bar esc lcd grid badge rear
node "$p/sheet.cjs" "$proof/clean"
```
