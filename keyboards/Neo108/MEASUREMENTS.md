# Neo108 装配与复现

## 结构依据

使用[尺寸图下半部](originals/dims.jpg)、[配列图](originals/layout.jpg)、[定位板](originals/plate-pp.jpg)和[装机照](originals/assembled.jpg)。外框 436.5 × 131.8 mm，前高 17.7 mm，后高 33.6 mm，倾角 7°。按 WK ANSI 排列 108 键，键距 19.05 mm，空格 6.25 U。功能行与数字行中心相隔 1.25 U。数字区和上方四键的首列中心在机身中心右侧 147.6375 mm，最后一列为 204.7875 mm。PgDn 下方保留独立银色嵌件。

[雾霾蓝壳体](originals/storm.jpg)用于对照饱和度和金属反光。工程的基础色为 sRGB #678598。实拍光照和白平衡未知，阳极色、金属件截面、分缝、接口与[配重](originals/weight.jpg)刻线按图片拟合。外观模型不含内部电路，不能作为加工图。[来源与校验值](originals/sources.json)记录商品图片链接和原始文件 SHA-256。

## 键帽与机位

[逐键表](3d/model/keys.json)的 code 对应物理键位，cap 对应 [FBB 总表](../../keycaps/FBB-Geometry/kit.json)中的单键 ID。x、y、z 是 Blender 中各键帽原点的毫米坐标，X 向右，Y 向后，Z 向上。u、h 表示占用的键宽和键高。art 和 frontArt 从套装的 2d 目录解析。表面采用[第二版 PBT 配方](../../keycaps/FBB-Geometry/3d/finish.json)，粗糙度 0.565，微纹理周期 3.2 mm。保留 [Cherry CAD 许可](3d/model/Cherry-CAD-MIT.txt)。

统一左前机位的方位角为 −31.78°，仰角 49°，滚转 20°。工程中的 01 至 08 为主机位，13 为底面，其余用于检查。F12 直接渲染保留透明背景。脚本按各机位的宽高和采样数渲染，经 Blender 合成到白底，底面单独使用下方柔光箱。

## 从素材库复现

在此目录使用 Blender 4.5.9 和 PowerShell。仅用于查看模型时可直接打开已内嵌纹理的工程。核对逐键来源时需同时保留素材库的 FBB 几何目录。

```powershell
$scene = "3d/model/Neo108-Storm-Blue-Geomet200.blend"
blender --factory-startup -b $scene --python-exit-code 5 -P 3d/model/verify.py
blender --factory-startup -b $scene --python-exit-code 5 -P 3d/model/render.py -- "$env:TEMP/Neo108-replay" left bottom
```

省略末尾的机位名可重渲染九张图。指定新输出目录以免覆盖成片。[坐标核验](3d/model/inspection.json)中的偏差仅反映工程与设定坐标之间的数值误差。
