# QK100 Mk2 草莓粉 · 正面结构初样 01

后续版本见 [材质与结构 02](3d/studio/STUDIO.md)。以下是保留的第一轮记录。

[离线交互预览](../../../../QK100Mk2-Pink.html) · [三区截图](../../../../QK100Mk2-Panel.png) · [前面板 STEP](3d/front/QK100Mk2-panel.step) · [原厂说明书](originals/official/QK100-Mk2-User-Manual.pdf) · [来源索引](originals/official/sources.json)

## 先分清三处功能

依据 [产品介绍](https://www.qwertykeys.com/products/qk100mk2)、[原厂介绍页](https://qwertykeys.notion.site/QK100-Mk2-3753d09009428020a3ffdc95a0a34a1d) 和 [说明书第 3、4 页](https://qwertykeys.notion.site/QK100-Mk2-User-Manual-32a3d09009428030897bd1c5f671f890) 建立部件表。所有左右方向按正常打字视角。官方称双屏，额外的一组声律灯和音量触控条位于功能键行。

| 部位 | 实物用途与结构 | 初样验证 |
| --- | --- | --- |
| End 与 Print 之间的横向组件 | 上方铭牌下嵌九段声律灯，随声音变化，可在网页驱动设为常亮。下方深色网纹面为触控条，向右增大音量，向左减小，按中央静音。[灯段和触控面](originals/official/08.jpg) · [结构图](originals/official/27.png) | 分开建灯段和触控面。拖动可见示意数值变化，点边缘不会静音。声律使用模拟信号。 |
| 导航列与数字区之间的上半部 | 竖向交互屏，下方槽内两颗实体圆键。左键换主题，右键操作当前主题。灵动岛可换背景、显示电量、连接模式和大小写等状态，右键切换展开、缩小和隐藏。打字猫响应输入。动物市场用右键开始或退出 60 秒打字游戏。[原厂特写](originals/official/26.jpg) | 独立镜片与按键。试按字母键可看猫爪变化。状态栏三态和倒计时可切换。画面、时钟及游戏为演示，未复刻完整固件。 |
| 两颗圆键下方 | 5 × 5 RGB 点阵，右下方胶囊键单独切换模式。打字模式显示最近输入的字符。另有雨滴、终端等效果。[原厂 S 字样](originals/official/30.jpg) · [网页驱动](https://www.qkcfg.com/) · [使用实测](https://post.smzdm.com/p/az85mkm0/) | 25 个发光单元。演示打字和雨滴。输入 S 后切至雨滴，再输入 K 保持雨滴。 |
| Esc 右侧 | 独立切换键盘背光模式的小圆键。它与点阵模式、声律灯分别控制。 | 点击切换点亮示意，未仿真整套灯效。 |

本地文件用支持 WebGL 的桌面浏览器打开。进入“三区”，再选“交互屏”“点阵”或“触控条”。支持旋转、缩放、双击复位，结构分色与线稿由相同几何体渲染。按键只在页面聚焦时响应，不监听系统全局输入、不采集麦克风、不改设备音量。

## 取形与复核

- 以[草莓粉原图](originals/official/12.jpg)和[原厂草莓粉相册](https://qwertykeys.notion.site/Strawberry-Pink-38b3d090094280cbbcfef65380a2ea83)核对键帽深浅及分件。[配列原图](originals/official/34.png)配合[组件正视图](originals/official/09.jpg)定位主键。直接提取图像轮廓及中心，未用生成图补齐结构。
- 标准按键按行计 16、19、19、17、17、12，共 100 键。灯光、主题、功能及点阵模式四颗额外按键单列。F1–F4、F5–F8、F9–F12 之间保留两道窄梁。草莓粉分为浅色 67 键、中色 26 键、深色 7 键。当前键帽曲面、颜色和行程为预览近似。
- 暂取 [Divinikey 产品资料](https://divinikey.com/collections/keyboard-kits/products/qwertykeys-qk100-mk2-keyboard)中的 415.05 × 130.81 mm 作为建模外廓起点，按 19.05 mm 键距对齐。布局数据原点在左后侧，向前为正，CAD 中向前为负 Y。前面板深度、镜片圆角、灯罩及触控条的下沉量仍需实测或斜视图验证。尺寸不可用于加工。
- 以[另一配色的原厂正视图](originals/official/25.jpg)的右、后边界为基准，从数字区分别跨三列和四行取水平、垂直比例。固定这两个尺度与同一原点，比较 9 个手工标注的中心。调整了点阵胶囊键位置、两轴点距、灯段间距、镜片和右圆键。该图已参与校准，不作独立验收。数值单位为原图像素，取点及跨配色误差仍存在。

| 对照组 | 首轮 RMS | 修订后 RMS |
| --- | ---: | ---: |
| 触控面、首尾灯段 | 8.54 | 3.16 |
| 点阵对角灯格、胶囊键 | 9.41 | 2.71 |
| 镜片、两颗圆键 | 6.04 | 3.61 |
| 九点合计 | 8.12 | 3.18 |

[投影明细](3d/front/anchors.json)的最大残差为镜片中心 5.41 px。[几何记录](3d/front/check.json)显示前面板 STEP 回读 78 个有效实体，106 对候选体积检查未检出重叠。此检查不含预览中的程序化键帽，也不覆盖整机装配。[浏览器测试记录](3d/front/runtime.json)包含预览文件散列、部件计数与交互结果。

## 复现

在本次工作区根目录运行。依赖现有 Python、OpenCV、OpenCascade、Node.js、Three.js、esbuild、Playwright 和 Chromium 环境。

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHONPATH=(Resolve-Path work/qk-hybrid/deps).Path
$env:PYTHONUTF8='1'
$p='outputs/KeycapPet/library/keyboards/QK100MK2/3d/front'
& $qkPython -B "$p/layout.py"
& $qkPython -B "$p/export.py"
& $qkPython -B "$p/anchors.py"
node "$p/build.cjs"
node "$p/validate.cjs" work/qk100/my-test
```

首版存档在工作区 work/qk100/fit-a，第二轮截图在 work/qk100/fit-b。panel-review.json 和 panel-seal.json 只记录三个正面部位的投影检查。整机的 assembly.json 仍在进行中。

## 后续建模边界

下一轮需用独立草莓粉斜视图核对屏窗深度、镶件与周围倒角、上梁转角和触控条边界，使用[拆分图](originals/official/32.png)及[开壳图](originals/official/07.jpg)核对侧壁、后部接口、底壳、配重与轴体。最终材质需要在不同机位复核。当前没有替换 KeycapPet 的已发布键盘，也没有生成该机型的安装包。

## 导航列校正

[新版键距、开孔及验收记录](3d/spacing04/README.md)涵盖 Studio、蓝色和银色试装、四套桌宠装配。Delete、PgUp、PgDn 和 ↑ 左侧的键帽底缘间隙由约 3.17 mm 调整为 0.95 mm。早期分版导出保留原状。

## 亮银表面复核

[亮银着色与机位对照](3d/silver05/README.md)沿用导航列校正后的几何。银色原配与三套试装共用新材质，五机位桌宠图集已更新。
