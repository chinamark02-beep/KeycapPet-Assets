# SOLO 60 装配依据与复建

## 图像与配列

- [发售页](originals/plate.jpg)上半部分的 SOLO63 轴位图为主依据。从截图坐标 (57.45, 1597.2) 建立网格，1U 约为 56.55 像素，实体键距按 19.05 mm 计算。五行均为 15U。共 64 个轴位，2U 左 Shift 和 1U 右 Shift 间保留斜杠。底排空格右侧有五颗 1U。方向键和 Delete 的选择参考兼容的 EV63、八宝 60HE 装机照，功能由实际 PCB 固件决定。
- 正面与斜视使用不同底排，仅用于核对外框、阳极红和切边。开盖照用于区分前端刻字、上盖和拉杆。后侧与底面用于核对银色连接件、铭牌、脚贴和锁扣。五张带平台水印的参考照片仅在本地保存。[发售页摘要](originals/sources.json)随项目提供。色彩核对使用正面照上框采样区的 RGB 中位数（208、46、43）。[粉色装机](https://www.bilibili.com/video/BV1t7UbzPExv/)和[展会样机](https://www.bilibili.com/video/BV1FVsp6FEeV/)仅补充侧面外形。
- 从[安可拉的灯](../../keycaps/Ancore-Light/)取帽，复用 [EVO80 的主题键选择](../EVO80/3d/scarlet/ancore-light.json)。短键使用同套兼容件 Shift2、Shift1、Alt1u、FnTsangan 和 DeleteR1。几何、纹理与金属漆来自套装母版。

## 本次拟合和复核

模型红框约 298.5 × 112 mm，含两侧拉杆约 306.2 mm 宽。前端名义高度 16.6 mm，倾角 8.25°。这些数值来自照片估计。右侧机构按左侧推断，USB 接口、细字和内部构件有简化。快拆结构以闭合位置展示，无运动仿真，尺寸不可用于加工。

首轮前沿偏橙，随后调整阳极红基色、前补光和反射卡。正面上沿保留亮切边，前壁比参考照稍亮。照片白平衡和棚灯会影响观感。着色以 Blender 工程为准，通用 GLB 查看器的环境光和清漆实现可能带来差异。

回读 GLB 后比对每个键帽的套装 ID、CAD 行号、宽度和网格。投回截图后，64 个轴心在单一坐标轴上的最大偏差约 0.64 px。截图手读精度与实物制造误差无关。键帽包围盒最小间隙约 0.95 mm。工程含 64 个独立帽体和 64 张已打包的文件贴图。

## 本地复建

在仓库根目录使用 Windows PowerShell、Python 3.12、Blender 4.5 LTS，检查机位需要 OpenGL 3.3。将 `$bl` 指向 Blender 程序。本次使用 Blender 4.5.9。仅浏览成片时无需安装依赖。

~~~powershell
$bl = 'blender.exe'
$d = 'library/keyboards/Matrix-SOLO-60/3d'
$m = "$d/model"
$out = 'artifacts/solo60'
python -m pip install numpy Pillow shapely mapbox-earcut moderngl glcontext
python -B "$m/inspect_model.py" "$out/check"
python -B "$m/validate.py" "$out/check"
& $bl -b --factory-startup --python-exit-code 2 -P "$m/reopen.py" -- "$out/check"
python -B "$d/preview/preview.py" "$out/SOLO60.html"
~~~

下列命令重新生成素材库中的 GLB 和装配表，并把新工程及渲染图另存到 `artifacts`。在独立副本中运行可保留原版模型。

~~~powershell
python -B "$m/model.py"
& $bl -b --factory-startup --python-exit-code 2 -P "$m/studio.py" -- "$out" 18 2184 left,catalog,detail,bottom save
& $bl -b --factory-startup --python-exit-code 2 -P "$m/studio.py" -- "$out" 13 1848 rear,side,top,typing,macro
~~~

工程时间轴第 1 至 13 帧依次为俯视、打字、前斜、左前斜、后侧、斜上、左侧键帽、侧面、底部、后桥、方向区、侧面斜视和正视。第 4 帧使用桌宠的[统一左前斜机位](../../../src/three/left-view.json)。
