# DYAD 80 · Cyan × GMK Vaporwave W2

![左前斜视角，桌宠原生合成](3d/preview/left.png)

[Blender 工程](3d/studio/Cyan.blend) · [装配清单](assemblies.json) · [逐键模型](../../keycaps/GMK-Vaporwave-W2-Hiragana/) · [运行时图层](3d/builds/cyan-vaporwave/) · [下载桌宠包](https://github.com/chinamark02-beep/KeycapPet-Assets/releases/download/keycappet/dyad80-cyan-vaporwave.zip)

采用 F12、ANSI、WKL 主键盘和 7u 空格。84 颗键帽按[选键表](../../keycaps/GMK-Vaporwave-W2-Hiragana/assembly-map.json)的 DYAD → tkl 读取，键码和独立模型中的键帽 ID 一致。选用平假名副刻、深紫 Esc 和深紫回车。独立数字盘和 6.25u 等兼容键保留在键帽库中。

## 形状和表面

- [外形及配列](https://ktechs.store/pages/dyad-tkl-pad)采用宽 359.6 mm、深 136 mm、前高 18.54 mm 和 7° 倾角。前高从去倒角前的前沿量起，不含脚垫。模型按毫米制作。轴位和开口用 19.05 mm 键距拟合，内件只保留键缝可见部分。
- 保留定稿的 Cyan 细颗粒金属表面、两层壳体、倒角、前沿分缝、底部双窗和钢色配重。[湖青低机位](https://www.keebzncables.com/cdn/shop/files/cyan-3_8eea77ca-df5e-436b-9ac5-1b7a12e98f09.webp?v=1784352161&width=1080)与[配重近景](https://ktechs.store/cdn/shop/files/Dyad_Cyan01_169.webp?width=1060)用于目视拟合。颜色、粗糙度、配重槽及接口位置未经实物测量。
- [GMK Vaporwave W2](https://novelkeys.com/products/cyl-vaporwave-w2) 的模压 ABS 使用独立法线和粗糙度贴图。键帽表面和字符共用光泽，保留 Cherry 各排曲面与定位条。几何来源见 [Cherry CAD 许可](licenses/Cherry-CAD-MIT.txt)。

## 复现五个机位

在已初始化素材子模块的 KeycapPet 主项目中运行。使用 Blender 4.5、Python、NumPy、Pillow 和 Windows .NET Framework 的 csc。指定 Blender 程序、全新缓存和输出目录。默认使用 CPU，支持 OptiX 时可在两条 Blender 指令末尾添加 `--cycles-device OPTIX`。

~~~powershell
$studio = Resolve-Path library/keyboards/DYAD80/3d/studio
& $blender --factory-startup -b "$studio/Cyan.blend" --python-exit-code 5 -P "$studio/capture.py" -- "$cache/Cyan" plates
if ($LASTEXITCODE) { throw 'plates' }
python -B "$studio/bake.py" depth "$cache"
if ($LASTEXITCODE) { throw 'depth' }
& $blender --factory-startup -b "$studio/Cyan.blend" --python-exit-code 5 -P "$studio/capture.py" -- "$cache/Cyan" caps
if ($LASTEXITCODE) { throw 'caps' }
python -B "$studio/bake.py" bake "$cache" "$candidate"
if ($LASTEXITCODE) { throw 'bake' }
~~~

工程内嵌贴图，时间线第 1 到 5 帧依次切换左前斜、打字、前斜、俯视、后斜。逐键沿本地负 Z 轴移动 3.6 mm，包含静止与触底在内共七档。后下方机位只保留壳体未遮挡的键帽像素。桌宠采用透明背景，支持原色、变色和透明度反馈。灯光关闭。

[打字](3d/preview/typing.png) · [前斜](3d/preview/front.png) · [俯视](3d/preview/top.png) · [后斜](3d/preview/rear.png)
