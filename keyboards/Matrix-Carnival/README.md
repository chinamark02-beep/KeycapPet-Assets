# Matrix Carnival 十周年

[裸套件预览](3d/preview/kit.jpg) · [装配清单](assemblies.json) · [机位](3d/model/left-view.json)

## 杏仁白 × FBB 几何

![左前斜](3d/preview/C06/left.png)

[模型](3d/model/C06.blend) · [逐键装配](3d/model/C06.json) · [键帽](../../keycaps/FBB-Geometry/) · [布局](3d/builds/almond-geometry/layout.json) · [俯视](3d/preview/C06/top.png) · [打字](3d/preview/C06/typing.png) · [前斜](3d/preview/C06/front.png) · [后斜](3d/preview/C06/rear.png)

## 亚麻 × GMK Earth Tones

![左前斜](3d/preview/C08/left.png)

[模型](3d/model/C08.blend) · [逐键装配](3d/model/C08.json) · [键帽](../../keycaps/GMK-Earth-Tones/) · [布局](3d/builds/linen-earth-tones/layout.json) · [俯视](3d/preview/C08/top.png) · [打字](3d/preview/C08/typing.png) · [前斜](3d/preview/C08/front.png) · [后斜](3d/preview/C08/rear.png)

## 松石绿 × GMK Analog Dreams

![左前斜](3d/preview/C13/left.png)

[模型](3d/model/C13.blend) · [逐键装配](3d/model/C13.json) · [键帽](../../keycaps/GMK-Analog-Dreams/) · [布局](3d/builds/turquoise-analog-dreams/layout.json) · [俯视](3d/preview/C13/top.png) · [打字](3d/preview/C13/typing.png) · [前斜](3d/preview/C13/front.png) · [后斜](3d/preview/C13/rear.png)

## 葵花黄 × 指尖文创 哥斯拉

![左前斜](3d/preview/C23/left.png)

[模型](3d/model/C23.blend) · [逐键装配](3d/model/C23.json) · [键帽](../../keycaps/ZJWC-Godzilla/) · [布局](3d/builds/sunflower-godzilla/layout.json) · [俯视](3d/preview/C23/top.png) · [打字](3d/preview/C23/typing.png) · [前斜](3d/preview/C23/front.png) · [后斜](3d/preview/C23/rear.png)

十周年采用 84 键 WKL 配列。06 杏仁白、08 亚麻和 13 松石绿的第 2 版沿用原造型与底色，采用与葵花黄相同的多尺度喷涂方法。杏仁白保留细闪。三个配色的颗粒与反光均按视觉效果拟合。FBB 几何的两颗 Alt 和 7u 空格沿用展示稿中的配列适配，实物购买前另行核对尺寸。哥斯拉版本采用套内 1.5u 米色 Ctrl、Alt 和 7u 彩色空格。

08 亚麻采用浅杏底深青字，Esc 与主回车同为棕底浅字。Esc 配色在本装配中单独指定，独立键帽库的默认颜色不变。

十周年与 MY-2K 1999 共用葵花黄喷涂材质，底色输入为 #D69F00。细砂起伏随入射光呈现明暗变化，参数根据实拍拟合。哥斯拉版按托盘使用红色 Esc。灯窗是固定装饰。Smile 的行高及弧度按照片拟合。具体装配配色见逐键清单，颜色输入只供复现渲染。配色、结构和行程均供桌宠显示，不能直接作为实物加工尺寸。

## 重建图集

Blender 4.5.9、Python 3.12、Pillow、NumPy、Windows .NET Framework 4 的 64 位编译器和 [KeyDepth.cs](../QK60HE/3d/studio/KeyDepth.cs)。五个机位按时间轴第 1 至 5 帧切换，后斜可见底板，完全遮挡的键无需绘制。每个可见按键按板面法向在 0 至 3.6 mm 生成七档投影。按键效果支持明暗、变色与透明度，动态背光关闭。

从此套件目录运行。把 $id 设为模型文件名去掉扩展名。按机位或模型生成独立缓存。

```powershell
$id = 'C23'
$cache = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$pass = Join-Path $cache $id
blender --factory-startup -b "3d/model/$id.blend" --python-exit-code 5 -P 3d/model/capture.py -- $pass plates
python -B 3d/model/bake.py depth $cache
blender --factory-startup -b "3d/model/$id.blend" --python-exit-code 5 -P 3d/model/capture.py -- $pass caps
python -B 3d/model/bake.py bake $cache "$cache/builds"
```
