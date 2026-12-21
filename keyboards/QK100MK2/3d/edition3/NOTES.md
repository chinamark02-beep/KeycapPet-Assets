# QK100 Mk2 草莓粉 · 03

[交互预览](../../../../../../QK100Mk2-03.html) · [五机位演示](../../../../../../QK100Mk2-03-Motion.mp4) · [可编辑 Blender 场景](../../../../../../QK100Mk2-03.blend) · [上一版](../studio/STUDIO.md)

先打开交互预览，点击「拆帽」并按住 G 或 H，再松开。切至「长键」并按住左 Shift，可查看三个支点。切至「帽底」可单独旋转 G 和左 Shift。音量、静音、背光和屏幕为网页内演示，不会修改系统设置。

## 参考和版本

沿用 02 的 CAD 外壳、100 键位置和原有装配坐标。复用文件为同级 studio 目录中的 panel.json 和 layout.json，上一版 STEP 只覆盖该版外观件。03 的可动机构、空心键帽和加强筋为程序生成的三角网格，分组留在 Blender 文件内。三个正面功能区的使用方式见 [官方手册](../../originals/official/QK100-Mk2-User-Manual.pdf)，参考文件见 [来源记录](../../originals/official/sources.json)。

| 检查对象 | 取证与实现 |
| --- | --- |
| 草莓粉 | [官方整机图](../../originals/official/12.jpg) 作为配色及投影基准。分别调节键帽顶面横向明暗、前裙壁、右裙壁和前沿回光。字母、F 行和数字上标分别调整。 |
| 触控和灯窗 | [声律灯](../../originals/official/08.jpg) 与 [点阵](../../originals/official/30.jpg) 独立。灯格发光按 25 个真实位置在烟色罩片内扩散。Esc 旁金属件与右侧亮面铭牌分别控制反光。 |
| 轴与帽 | [帽底](../../originals/official/28.jpg) 和 [轴壳](../../originals/official/29.jpg) 支持外观和运动关系。100 个主轴和 8 组长键辅助轴对应 116 个套筒，钢丝固定展示。3.6 mm 行程、十字孔和内腔尺寸为视觉拟合，未复刻电气触点。 |
| 离线图 | dump.cjs 导出同一份几何和变换。photograph.py 使用 Cycles 独立布光并打包四张纹理。盖片内表面退让 0.012 mm 消除共面暗斑，外轮廓不变。灯和屏幕取静态内容，时间线演示 8 次按键。 |

## 复核

[整机同角度对照](../../../../../../QK100Mk2-03-Overview.png) · [面板局部](../../../../../../QK100Mk2-03-Compare.png) · [八处特写](../../../../../../QK100Mk2-03-Details.png) · [取样位置](../../../../../../../work/qk100/edition3/survey/fit-final.png) · [检查记录](../../../../../../../work/qk100/edition3/plan.json)

| WebGL 版本 | 71 处不含印字区域的 sRGB 平均通道绝对差 |
| --- | ---: |
| 02 | 21.60 |
| 第一轮 | 9.07 |
| 第二轮及交付版 | 6.23 |

每处使用 9 × 9 像素的通道中位值，范围 0 至 255。整机、Esc 和右区的相机矩阵与 02 相同。以相同官方图片调色并复查，衡量的是固定区域的匹配程度，不能据此推算整机几何精度、校色仪读数或 Cycles 色差。印字仍为近似，点阵扩散和高光随渲染方式有区别。

持续位移检测覆盖帽与固定件、轴芯与固定件及帽筒与轴芯。另对 G、左 Shift、Enter 的按住和回弹做浏览器测试。Blender 重新打开后复测 G、空格和 Enter。导出短片为实时版五机位，1440 × 720，24 fps，205 帧，无音轨。

## 在本项目中复核或重建

从工作区根目录加载 work/qk-finishing/environment.ps1，在 PowerShell 中设置脚本目录和新的证据目录。build.cjs、compare.cjs 和 sheet.cjs 会重写 03 交付文件，使用前保留已有快照。

```powershell
. ./work/qk-finishing/environment.ps1
$e='outputs/KeycapPet/library/keyboards/QK100MK2/3d/edition3'
$r='work/qk100/edition3/reproduction'
$blender='work/qk-e/blender-4.5.9-windows-x64/blender.exe'
node "$e/build.cjs"
node "$e/validate.cjs" "$r/check"
node "$e/compare.cjs" "$r/fit-new"
& $qkPython -B work/qk100/edition3/survey/sample.py "$r/fit-new" --sheet
$env:QK_STILL='1'
node "$e/capture.cjs" "$r/shots" bar esc lcd grid mechanical stabilizer socket badge
node "$e/sheet.cjs" "$r/shots"
node "$e/dump.cjs" "$r/browser"
& $blender -b -t 8 -noaudio --factory-startup --python-exit-code 2 -P "$e/photograph.py" -- "$r/browser" 2420 Hero Cluster Switch Stabilizer cuda save publish
& $blender -b outputs/QK100Mk2-03.blend --python-exit-code 2 -P "$e/verify_scene.py" -- "$r/reopen.json"
node "$e/motion.cjs" "$r/frames"
& $blender -b --factory-startup --python-exit-code 2 -P "$e/encode.py" -- "$r/frames"
```
