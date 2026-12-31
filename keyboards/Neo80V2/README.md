# Neo80 V2 · RAW 阳极紫 × JTK 幻境

![左前斜视](3d/preview/left.png)

[桌宠 ZIP](https://github.com/chinamark02-beep/KeycapPet-Assets/releases/download/keycappet/neo80v2-raw-purple-illusion.zip) · [Blender 工程](3d/model/Violet.blend) · [套件预览](3d/preview/kit.jpg) · [逐键装配表](3d/model/keys.json) · [独立键帽](../../keycaps/JTK-Illusion/)

在 KeycapPet 搭配库点刷新，搜索 Neo，选择下载并使用。透明背景，输出 1680 × 720。另有[俯视](3d/preview/top.png)、[打字](3d/preview/typing.png)、[前斜](3d/preview/front.png)和[后斜](3d/preview/rear.png)。后斜从底部观察，壳体完全挡住的按键无需绘制。

## 装配

按官方 RAW 阳极紫与 JTK 幻境的配色示例，将 108 键示例中的主区重排到 Neo80 V2 的 87 键位置。保留浅紫 Esc、主回车、空格和方向键。阶梯 Caps Lock 的轴座向左偏移 0.25 U。外壳保留弧形刀纹、折面槽和金属小锭，材质与细节依照片拟合。

[装配清单](assemblies.json)中的 [layout](3d/builds/raw-purple-illusion/layout.json) 使用逐键表的 runtime 标识。底排 Fn 位响应系统菜单键 ContextMenu，硬件层 Fn 本身可能没有系统输入。每键七档行程，支持明暗、颜色和透明度效果，背光关闭。保留 [Cherry CAD 许可](licenses/Cherry-CAD-MIT.txt)。

## 重建桌宠图集

使用 Blender 4.5.9、Python 3.12、NumPy、Pillow 和 Windows .NET Framework 4 的 64 位 C# 编译器。从当前键盘目录运行，保留素材仓库内共用的 [KeyDepth.cs](../QK60HE/3d/studio/KeyDepth.cs)。输出到新的临时目录。修改模型或机位后重新生成所有中间图。

```powershell
$cache = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$passes = Join-Path $cache 'Violet'
blender --factory-startup -b 3d/model/Violet.blend --python-exit-code 5 -P 3d/model/capture.py -- $passes plates
python -B 3d/model/bake.py depth $cache
blender --factory-startup -b 3d/model/Violet.blend --python-exit-code 5 -P 3d/model/capture.py -- $passes caps
python -B 3d/model/bake.py bake $cache "$cache/builds"
```

默认使用 CPU。兼容的 NVIDIA 设备可以在两条 Blender 命令末尾加上 `--cycles-device OPTIX`。取景采用[左前斜机位参数](3d/model/left-view.json)。与 [baked](3d/builds/raw-purple-illusion/baked/) 对照时，关注遮挡、透明边缘和每档行程，降噪结果会随设备略有差异。
