# Evoworks EVO75 阳极紫 · 外观模型 01

此版供外观审查。浏览器可直接打开 EVO75-Tyrian.html，支持拖动旋转、滚轮缩放、双击复位、点按、取下键帽和切换灯窗。灯窗仅作发光预览，按键试压行程取 3.35 mm。未更改桌宠菜单和安装包。

## 装配

- EVO75-Tyrian.glb 为独立整机，单位米，Y 向上。带 80 个独立键帽、灯效控制组件和可见轴体，共 391 个网格实例。导入其他软件后需要另设环境光，GLB 不包含网页的影棚灯光、阴影及交互。
- EVO75-Tyrian.step 为外壳、按键灯窗、底座、配重、脚垫、后接口等 50 个 CAD 实体，单位毫米。顶视时 X 向右、负 Y 向前、Z 向上。原配键帽和可见机械件在整机 GLB 中。配重字标以表面纹理表现。
- 相机含 56° 打字透视、左右前与后下透视、俯视、底视和局部特写。正面垂直于上盖，底面垂直于桌面。配重侧读图时，接口位于图面右侧。

## 标定和推断范围

[产品介绍](https://www.qwertykeys.com/collections/pre-built-keyboard-collection/products/evo75) 和 [规格线图](https://cdn.shopify.com/s/files/1/0646/8249/2117/files/1f2cb21ecae37eafa392361b2c68072c.png?v=1753998719) 给出长宽 323.35 × 143.42 mm、前高 19.3 mm 与倾角 8°。按上盖坐标建外框，角度施于桌面基准。导入 GLB 后沿桌面量得的包围盒深度与上盖进深略有不同。

参考[同色顶图](https://www.ticktype.com/cdn/shop/files/1e48736ccf1a588ee9d8adb87df73575.png?v=1780564721&width=1946)、[原厂斜视图](https://www.qwertykeys.com/cdn/shop/files/e552f2b5d7c22f2b2df3fae588eccf0c.png?v=1792577783&width=5120)、[同色底图](https://res.cloudinary.com/milktooth/image/upload/c_limit%2Cw_2048/f_auto/q_auto/v1753492929/keyboard-photos/EVO75/EVO75_Anodized_Tyrian_2_fjkwua?_a=BAVAZGB00)、[异色右侧参考](https://www.ticktype.com/cdn/shop/files/ee1a9c10c4ec157128966025d08568da_123c6562-716a-4e49-8a85-221c763880e7.png?v=1783396821&width=1946) 和 [异色实拍](https://kbd.news/Evoworks-Evo75-review-2725.html)。参考索引 originals/sources.json 记录文件用途和哈希。

| 部位 | 图像拟合与设计取值，非原厂公差 |
|---|---|
| 键区 | 19.05 mm 节距，Esc 中心 (18.80, 22.17)，首行至数字行间距 25.40 mm，F 区左右各有 3 × 11 个灯孔 |
| 上框 | 外圆角约 10.3 mm，内收台沿高 0.55 mm |
| 星芒 | 圆心距左、后边分别约 304.43、104.69 mm，右侧三段灯窗及铭牌分立 |
| 下壳 | 三次曲面放样，沿 8° 桌面切出配重与脚垫座。配重约 260.23 × 67.94 mm |
| 后侧 | 从打字者一侧定位，USB-C 中心距左端约 55.1 mm，拨杆中心在 73 mm 附近 |

手中没有实物和原厂 CAD。模型在正投影下比同色产品图稍暗，侧面后排键帽投影略高。键帽采用库内 13 种 Cherry 外形与按图重绘的印花。外壳细倒角、底座曲率、铭牌槽深、轴座和灯窗内部均有估计。脚垫环面微字、灯芯纹理和内部 PCB、电池及锁付结构未重建。此版不用于生产开模或装配公差分析。

## 核查与复现

1. 工程位于 KeycapPet/library/keyboards/EVO75/3d/model，原配键帽位于 KeycapPet/library/keycaps/EVO75-Tyrian。case.py 和 cad.py 通过 OpenCascade 生成 CAD 和表面网格，section.py 校验后缘。初次高阶曲面末端回折，已改用三次放样，沿中截面每 0.05 mm 检查 325 个高度。
2. build.cjs 读取本地键帽、body.json 与 weight.svg 构建离线网页。proof.cjs 在 Chromium 中输出定机位渲染并回读 GLB。sheets.cjs 以法线、深度和分件编号生成图表。每行深度独立归一，越亮越靠近镜头。
3. audit.py 复核 STEP 摘要、键帽配列、节点、纹理、单位换算、脚垫高度和页面内嵌数据。3d/review/assembly.json、cad.json 及 assessment.json 分别记录装配、实体和目视检查。CAD 的实体干涉检查覆盖 STEP 内部，未检验可动机构的制造配合。
4. 模型包附整机、CAD、离线网页、视图和核查记录。项目中保留生成脚本及逐轮试片。