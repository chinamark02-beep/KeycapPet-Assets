# FBB 红警 · RED ALERT

按 FBB 设计、XXKEYCAPS 署名的[配列图](originals/FBB红警.png)复原。原图为 1200 × 1200 像素。整套含 **145 颗键帽**，使用 23 种行高、尺寸与帽形组合。[完整 GLB](3d/model/fbb-red-alert.glb) 保留独立节点。[套件清单](kit.json) 记录每颗的底色、印花、尺寸、位置和原图行号。

| 分区 | 颗数 | 主要内容 |
| --- | ---: | --- |
| 基础 | 87 | 灰色 Esc、红色数字行和导航上排、象牙色方向键及 6.25 U 空格 |
| 数字区 | 17 | 红色四键运算行、灰色双高加号和回车、2 U 零 |
| 兼容 | 23 | 7 U 底排 7 颗、阶梯 Caps、ISO 回车、短退格、两颗竖线、两颗短 Shift、额外 B 与零、四颗导航、1 U Alt、Ctrl 和 Fn |
| 分体空格 | 2 | 2.75 U 与 2.25 U |
| 主题 | 16 | 红灰投放标志、奔跑人形、FBB、樱桃、电脑、小猫、正在输入、比心、CHERRY 回车、像素外星人、情书及四颗红白小兽 |

## 印花与帽形

[141 份透明 SVG](2d/art/) 均已转曲，四颗凸面空格留白。红底使用浅象牙色字，其余底色使用深红字。保留了数字 2 右侧的爱心、问号键的疑惑表情、退格的 Clear 副刻和三种回车箭头。原图的宽度标记只用于确定尺寸。红白小兽在 1.25 U 和 1.5 U 各有两颗，分别编号。

配列图上 R4、R3、R2、R1 依次对应 Cherry CAD R1 到 R4。F、J 和数字区 5 使用定位条。图中没有注明材质、印刷工艺和厚度，本次按库内 Cherry 帽形和[哑光 PBT 热升华材质](3d/finish.json)拟合。色值取自总表中避开高光和阴影的区域，并按渲染效果估计。字体、红白小兽五官、比心手势和人形边缘按可辨轮廓重绘。垃圾桶旁四个小字各约 5 × 5 像素，保留可见点阵，无法可靠辨认原文。

## QK100 Mk2

[100 键取键表](qk100-map.json)以主配为基础，换用 1 U Fn、红色 R4 Delete、灰色 R3 PageUp 与 R2 PageDown。原图仅有 R3 和 R1 两颗 End。取键表保留主配灰色 R3 End 印花，装配到最上排时虚拟换用图表 R4 帽形，整套清单保留原行高。[展示配置](presentation.json)另提供樱桃回车和红白小兽等图案的搭配，独立于取键表。

## 重建

在 Windows 本目录运行 `python -B build_kit.py`，由 [red_ink.py](red_ink.py) 与 [novelties.py](novelties.py) 生成基础和主题印花。脚本通过 GDI+ 读取 Arial、Arial Black、Times New Roman 与微软雅黑轮廓，检查键位重叠、各区数量以及目标键盘的尺寸和排高。已生成的 SVG 和 GLB 可在无上述字体的设备上查看。

从 KeycapPet 项目根目录运行以下命令导出模型并比对嵌入印花。

```powershell
$kit = 'library/keycaps/FBB-Red-Alert'
python tools/keycaps/build.py "$kit/kit.json" --paint "$kit/3d/finish.json" --out "$kit/3d/model"
python tools/keycaps/verify.py "$kit/3d/model/fbb-red-alert.glb" --resvg vendor/resvg/resvg.exe
```
