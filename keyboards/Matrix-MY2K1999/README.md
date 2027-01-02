# Matrix MY-2K 1999

[裸套件预览](3d/preview/kit.jpg) · [装配清单](assemblies.json) · [机位](3d/model/left-view.json)

## 葵花黄 × 指尖文创 哥斯拉

![左前斜](3d/preview/M23/left.png)

[模型](3d/model/M23.blend) · [逐键装配](3d/model/M23.json) · [键帽](../../keycaps/ZJWC-Godzilla/) · [布局](3d/builds/sunflower-godzilla/layout.json) · [俯视](3d/preview/M23/top.png) · [打字](3d/preview/M23/typing.png) · [前斜](3d/preview/M23/front.png) · [后斜](3d/preview/M23/rear.png)

78 键。右上角两键对应 PageUp 与 PageDown。按装机参考图布置左蓝右紫灯窗、点阵和深色铭牌。左底排为 Ctrl、怪獣、決戦，键码为 ControlLeft、MetaLeft、AltLeft。右侧哥斯拉和東宝分别对应 AltRight、ControlRight。彩字空格宽 6.25u。

哥斯拉版按托盘使用红色 Esc。十周年与 MY-2K 1999 共用葵花黄喷涂材质，底色输入为 #D69F00。细砂起伏随入射光呈现明暗变化，参数根据实拍拟合。具体装配配色见逐键清单，颜色输入只供复现渲染。灯窗是固定装饰。Smile 的行高及弧度按照片拟合。配色、结构和行程均供桌宠显示，不能直接作为实物加工尺寸。

## 重建图集

Blender 4.5.9、Python 3.12、Pillow、NumPy、Windows .NET Framework 4 的 64 位编译器和 [KeyDepth.cs](../QK60HE/3d/studio/KeyDepth.cs)。五个机位按时间轴第 1 至 5 帧切换，后斜可见底板，完全遮挡的键无需绘制。每个可见按键按板面法向在 0 至 3.6 mm 生成七档投影。按键效果支持明暗、变色与透明度，动态背光关闭。

从此套件目录运行。把 $id 设为模型文件名去掉扩展名。按机位或模型生成独立缓存。

```powershell
$id = 'M23'
$cache = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$pass = Join-Path $cache $id
blender --factory-startup -b "3d/model/$id.blend" --python-exit-code 5 -P 3d/model/capture.py -- $pass plates
python -B 3d/model/bake.py depth $cache
blender --factory-startup -b "3d/model/$id.blend" --python-exit-code 5 -P 3d/model/capture.py -- $pass caps
python -B 3d/model/bake.py bake $cache "$cache/builds"
```
