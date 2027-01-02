# Matrix PLATO Series · Chapter 2 S2 花

## 1.16.1 喷涂与圆角

[葵花黄](3d/preview/sunflower-hose.png) · [海蓝](3d/preview/sea-hose.png) · [套件](3d/preview/kit.jpg)

两色共用同一圈外壳轮廓。每个圆角由 14 段加密到 56 段，按放样曲面计算连续法线，保留孔壁及切口的硬边。左前角半径 8.1 mm 处的最大弦高误差从约 0.0127 mm 减至约 0.0008 mm。外形尺寸、配重、花饰、键位和行程保持不变。

[材质库](3d/spray.blend) 含两色各三种表面。[装配脚本](3d/coating.py) 以毫米为单位统一上壳、回边和下壳的纹理坐标。底层起伏、喷砂颗粒与微细高光在 Cycles 中参与照明。GLB 提供网格与基础色，复现成品纹理需运行 Blender 脚本。下文 1.15.1 的双尺度纹理及 Powder 合成通道仅记录旧工艺。

[产品页](https://www.matrixlab.store/products/plato-series-chapter2-s2) · [官方文档](https://matrixlab.notion.site/plato-series-chapter2-s1-s2) · [S2 画廊](https://matrixlab.notion.site/29d0d20fae78807dbd77c7b227a5a501) · [本地来源、尺寸与校验码](originals/sources.json)

## 依据和取舍

| 项目 | 模型值 | 依据与限制 |
| --- | --- | --- |
| 上壳 | 363 × 143 mm，6° | [尺寸图](originals/n0.png) 的俯视外廓与使用倾角。上壳沿键盘局部法向取 19.9 mm，竖向前缘约 20 mm。 |
| 前高 | 20 mm、参考 23.8 mm | 取自侧视标注。原图未给开关、钢板高度和键帽测点，23.8 不作为橡皮管最高点。 |
| 布局 | WKL 84，左右各 1U 封堵，底排 1.5 / 封堵 / 1.5 / 7 / 1.5 / 封堵 / 1.5 | [原厂布局](originals/n1.png) 和 [WKL 实拍](originals/p7.jpg)。使用阶梯 Caps。商店选项包含海蓝 WKL，介绍页首发清单仅列海蓝 WK。两色共用 WKL 结构。 |
| 键位 | 19.05 mm，F 区和主区相隔 1.30 个行距 | 轴距用通用规格，位置按图估计。84 个键码逐一映射到[现成橡皮管套件](../../keycaps/Monster-Rubber-Hose/README.md)，[选帽清单](3d/keymap.json)保留帽形、图案和宽度。 |
| 右侧铭牌 | 七瓣花半径 8.48 mm，灯窗外宽约 1U | [奶白局部](originals/p2.jpg)、[海蓝](originals/s2-Sea.jpg)、[葵花黄](originals/s2-Sunflower.jpg)交叉读形。像素字、心形、箭头和点阵环用路径重绘。金属花托、七瓣、芯部和两组双槽是独立几何。灯条用熄灯材质。 |
| 下壳 | 楔形后跟，配重约 309.6 × 80.6 mm，内嵌 1.23 mm | [底面](originals/p8.jpg)、[斜拍](originals/p9.jpg)与[嵌花](originals/p10.jpg)。参照 [黄](originals/n14.png) 和 [蓝](originals/n17.png) 判断喷砂金属、内切斜面和居中 USB-C，脚贴、螺丝、字形和刻槽为拟合值。 |

两色都是涂层版本。图纸没有公开的部分采用照片比例与可见边沿反推。局部高度、孔位和剖面曲率均未实测。外观件用于桌宠，开关为展示用简化件，未复原电路和内部紧固结构。该模型不可用作加工图。原厂图库只供造型和颜色对照，不随安装包分发。

## 材质与相机

1.15.0 初次校色时，葵花黄和海蓝的涂层基色分别采用 #D99D4A 和 #4B73A9。按同一规则在官方近照与俯视壳体中选出蓝或橙黄色像素并取中位数。海蓝首版 (30,95,165)，复调 (56,100,154)，原照 (66,105,157)。葵花黄首版 (222,150,35)，复调 (205,144,54)，原照 (198,141,63)。取色只用来检查偏色，不能作为实物色差测量。金属花瓣与配重分别使用彩色金属与喷砂铝近似。帽体保留原厂高度和热升华 PBT，浅色空格为原套装 7U 素色。

### 1.15.1 喷涂复核

[葵花黄近摄](originals/s2-Sunflower.jpg)和[海蓝近摄](originals/s2-Sea.jpg)是表面判断的主要依据。两色在花饰周围均有细密不规则起伏，斜光下窄边比大面更亮。每色用一张左前斜视的原生画面和一张相应官方细节裁切让 Nano Banana 做对照。生成图里的灯窗和细字有变化，保留其对前壁亮度与细纹分布的提示，交付纹理由三维工程直接计算。桌宠运行时不调用生图服务。

当时采用双尺度底纹。喷涂外层按不透明颜料处理。GLB 顶壳、圆角回边、下壳的金属度依次为 0.028、0.038、0.032，基准粗糙度为 0.54、0.445、0.565，银色配重与花瓣保留金属材质。Blender 中用空间坐标连续生成起伏、细砂和粗糙度变化，海蓝细纹比葵花黄略明显。单独输出 Powder 通道保留去噪容易抹掉的细节，仅作用于涂层。参数用于视觉拟合，不能推断真实配方。

四个朝上的机位在键盘下方使用深灰遮光板，阻隔专拍配重的两盏灯，防止前壁下缘反向发亮。查看保存的 Blender 工程时，在时间轴选择 1 到 5 帧依次切换俯视、打字、前斜、左前斜和后斜。第 5 帧会自动移开遮光板。

固定 1680 × 720 左前斜视，以第 420 至 1119 列每列下沿向内取 6 至 18 像素作为前壁，39 至 48 像素作为上沿。按 sRGB 通道加权亮度统计，海蓝前壁均值从 98 降至 50，上沿 93 至 92。葵花黄前壁 136 至 89，上沿 148 至 144。十张底图的透明度与 1.15.0 逐像素相同，网格、键位、相机及键帽行程图集保持原样。

[相机](3d/cameras.py)按项目统一构图和相机坐标生成。俯视正交，其余透视。左前斜视采用 Kick75 参数，A 到 L 投影倾角约 −5.32°。使用 [Cycles 六盏面光](3d/studio.py)烘焙壳体。隐藏键帽的直接可见性，保留其静态遮光和反射。帽体由 [独立网格烘焙器](3d/bake.py)逐个投影，十二个方向估算柔光遮挡。每档向下移动 0.6 mm，共 3.6 mm，按压幅度为表现参数。真实灯光不会随操作实时重算。壳体和相邻键遮挡由深度确定。背视允许完全遮挡，整键琥珀由 Windows 客户端动态着色。猫爪只在打字和左前斜视启用。

## 重建

仓库根目录运行以下 PowerShell。将 $bl 指向 Blender 4.5 LTS，Python 3.12 环境需要 numpy、Pillow、shapely、mapbox-earcut、moderngl、glcontext 以及支持 OpenGL 3.3 的驱动。本次使用 Blender 4.5.9，导入现有 Cherry 键帽模型，无需联网。先在独立副本验证，再替换运行图集。

~~~powershell
$m = 'library/keyboards/Matrix-Plato-S2/3d'
$d = 'artifacts/plato-check'
python -B "$m/model.py"
python -B "$m/inspect_model.py" "$d/check"
& $bl -b --factory-startup --python-exit-code 2 --python "$m/studio.py" -- "$d" 32 100 save sunflower,sea none
& $bl -b --factory-startup --python-exit-code 2 --python "$m/studio.py" -- "$d" 96 100 case sunflower,sea top,rear,left,front,typing
python -B "$m/bake.py" "$d"
~~~

[葵花黄 GLB](3d/models/plato-flower-sunflower.glb) · [海蓝 GLB](3d/models/plato-flower-sea.glb) · [桌宠能力](assemblies.json)。两个文件内的 84 颗键帽可分别选取，节点命名为 Key. 加键码。模型用米，脚本中的尺寸用毫米。
