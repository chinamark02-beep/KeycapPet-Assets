# QK60 HE 超淡粉 · D 版材质复烘焙

这里使用 F 版壳体和 D 版材质的 [Blender 工程](QK60HE-Press.blend)，为 Windows 桌宠生成五个固定视角的中性键帽图集、壳体和逐键 LED 权重。三维建模阶段的 D 版网格、Nano Banana 的材质参考图和成片 MP4 都不参与烘焙。更换这些参考图不会改变输出。修改透光、折射或铭牌表面时，在 Blender 工程里保存材质改动后重新捕捉。

## 输入与坐标

- [装配清单](../../assemblies.json) 选用 `qk60he`、`stock-frost` 和 `QK60HE-Frost`。读取同一装配下的 [layout.json](../builds/stock-frost/layout.json) 与 [leds.json](../builds/stock-frost/baked/leds.json)。这两份数据中的键码和次序应一致。61 键采用 19.05 mm 键距，五排依次 14、14、13、12、8 颗。
- `capture.py` 使用第 1 帧的灯光、材质和相机。每键的 `F cap <code>` 和 `F box <code>` 两组沿局部 Z 轴负向同步下压，轴座保持固定。从 0 到 6 档共 3.4 mm。录制时仅在内存里解除按键位移动画，不保存回工程。
- 相机为 `Studio · <机位>`。先拍 1680 × 944 透明画面，再原比例取纵向第 112 至 831 行，得到 1680 × 720。坐标从左上角的 0 开始。侧窗里的白板、轴壳、泡棉和外框都有独立遮挡。
- 左前斜视由 `capture.py` 在渲染时读取 [Kick75 公共机位](../../../../../src/three/left-view.json)，覆盖工程里旧的左前相机。方位角 −31.78°、俯角 49° 均相对桌面，镜头局部 Z 轴旋转 +20°。摄影距离取整机包围盒对角线的 2.1 倍，按 1680 × 720 的透视投影包住八个角并留 1.035 倍余量。键帽、壳体、遮挡和灯位同步使用该投影。其余机位沿用工程原值。

| 机位 | 观察方向 | 本版静止可见键数 | 七档分组补拍数 |
| --- | --- | ---: | ---: |
| `typing` | 正面打字 | 61 | 14 |
| `top` | 正交俯视 | 61 | 0 |
| `front` | 右前斜上 | 61 | 28 |
| `left` | 左前斜视，Kick75 透视 | 61 | 28 |
| `rear` | 从后下方看底盖和侧窗 | 3 | 5 |

后下方仅能直接看到 Enter、右 Shift 和 Fn 的一小部分。其余 58 个键仍登记物理键码。更换机位后，应根据真实可见性重新检查 `test_depth.py` 的预期键集合。

## 复现命令

在 KeycapPet 仓库根目录打开 PowerShell。使用 Windows x64、.NET Framework 4 的 64 位 C# 编译器、Blender 4.5.9 LTS 和外部 Python 3.12。已实测的外部依赖为 NumPy 2.3.5、Pillow 13.0.0、OpenCV 4.11.0。`capture.py` 由 Blender 的内置 Python 运行。下例假定 `blender` 和 `python` 已加入 PATH，也可以将变量换成绝对路径。

~~~powershell
$studio = (Resolve-Path 'library/keyboards/QK60HE/3d/studio').Path
$blend = Join-Path $studio 'QK60HE-Press.blend'
$blender = (Get-Command blender -CommandType Application).Source
$python = (Get-Command python -CommandType Application).Source
$cache = Join-Path (Get-Location) 'build/qk60he-studio-d'
$env:QK_DEVICE = 'OPTIX'
$ErrorActionPreference = 'Stop'

& $blender -b $blend -t 8 --python-exit-code 1 -P "$studio/capture.py" -- $cache
if ($LASTEXITCODE) { throw 'Capture failed' }
& "$studio/Measure-Depth.ps1" -Cache $cache
& $python -B "$studio/isolate.py" $cache
if ($LASTEXITCODE) { throw 'Isolation plan failed' }
& $blender -b $blend -t 8 --python-exit-code 1 -P "$studio/capture.py" -- $cache --hidden
if ($LASTEXITCODE) { throw 'Occluded surfaces failed' }
& $python -B "$studio/bake.py" $cache
if ($LASTEXITCODE) { throw 'Atlas bake failed' }
& $python -B "$studio/test_depth.py" $cache --rasterizer "$cache/KeyDepth.exe" --baked "$cache/qk60he/baked" --report "$cache/depth-qa.json"
if ($LASTEXITCODE) { throw 'Depth or atlas validation failed' }
~~~

无 OptiX 设备时可先设 `$env:QK_DEVICE = 'CPU'`，使用 OpenImageDenoise。建议串行运行两轮 Blender，避免重复占用显存。不要给 Python 加 `-O`，它会关闭数据断言。

## 各阶段的边界

1. `capture.py` 在缓存的各机位目录保存 `camera.json`、`geom.bin`、`zfar.txt`、固定层 `plate.png` 和七档整机 `full0.png` 至 `full6.png`。`camera.json` 记录工程 SHA-256、键心、投影矩阵和行程。几何包含上、下止点的真实三角网格投影。
2. `Measure-Depth.ps1` 在缓存内编译 `KeyDepth.exe`。每像素取 3 × 3 个样本。`static.bin` 的 0、1、2、3、4、5 依次代表背景、不透光结构、定位板或导光片、轴座、板侧边、底部导光块。`pose0.bin` 至 `pose6.bin` 按键保存裁切框、扣除固定件后的独立覆盖率、全装配首层覆盖率。透视机位按齐次坐标插值。
3. `isolate.py` 汇总七档遮挡关系，生成从远到近的 `order.json` 和可同时补拍的 `groups.json`。前者的键序号从 0 开始，后者的成员和灯位从 1 开始。`--hidden` 只补拍被其他键挡住的部分，保留其余物件的阴影与间接光。零档看不到的表面，在邻键下压后仍可能露出。
4. `bake.py` 只写入 `$cache/qk60he`。固定层的 `led-plate.png` 用红通道存灯位序号、绿通道存强度。移动层的 `led-atlas.png` 与 `atlas.png` 共用每档裁切位置。`view.json` 保存顺序和按压色。灯光以实物外观拟合，原生程序按时间或按键事件驱动幻彩、涟漪。只把验收过的 `qk60he/baked` 用于更新相同装配的成品目录，保留旧版供回退。缓存、Blender 工程、几何中间件和编译器不随桌宠分发。

## 续跑与复查

中途中断时可对原缓存重跑以上命令。完整的 PNG 会被复用。若改了工程、配列、按键次序、捕捉脚本、补拍方式或图像尺寸，请另起缓存目录。脚本自动检查工程哈希和左前机位参数。变更图集打包或灯光公式时可复用同一批捕捉，重新执行 `bake.py` 及验收即可。

只调一个机位时，用独立缓存，两个 Blender 命令末尾都加 `typing`，深度脚本加 `-Views typing`，`bake.py` 在缓存参数后加 `typing`，验收加 `--views typing`。`isolate.py` 会扫描缓存内所有机位，勿把其他试验的 `pose6.bin` 目录混入。单机位试验仍读取整份装配清单，不能直接作为完整安装包。

`test_depth.py` 的 `--rasterizer` 用独立的矩形遮挡样例检验正交和透视投影。真实机位检查壳体投影和固定层透明度轮廓的交并比，阈值为 0.995。对七档各自所有 9 个样本均被同一键占据的像素，检查绘制顺序是否与首层深度一致。`--baked` 还核对最终裁切、逐键透明度、光层范围和灯位编号。该检查不涉及实物尺寸公差，也不覆盖所有组合键的混合行程。

左前机位额外从相机世界矩阵反算角度和相机距离，核对透视矩阵及 `view.json` 的 `leftView`。见[本次左前机位验收记录](left-review.json)。壳体交并比为 0.9999002，2,999,858 个全覆盖像素中未发现错序，61 键均有七个行程切片。

使用 [原生自测](../../../../../src/native/Nut65Pet.cs) 再看 Shift 保持而 A 回弹的过程。以下示例在前述缓存目录输出三个 960 像素宽的画面。`src/native/KeycapPet.exe` 由 `src/native/build.ps1` 构建。

~~~powershell
$pet = (Resolve-Path 'src/native/KeycapPet.exe').Path
foreach ($frame in 6,3,0) {
    & $pet --self-test-view "$cache/qk60he" typing "$cache/shift-a-$frame.png" 960 color 100 "ShiftLeft=6,KeyA=$frame" ripple 0.25 'ShiftLeft@0,KeyA@0.16' | Out-Null
    if ($LASTEXITCODE) { throw 'Native check failed' }
}
~~~

对正式包还需从实际安装资源核对关灯、两个幻彩时刻、涟漪消散和后下侧窗，确认灯光没有越过外框，字样和透光跟随对应键帽。


[原生验收脚本](../../../../../tools/preview/check_qk60he.py) 支持重测候选资源和安装包解出的资源。以解包目录为例，输入为实际 EXE、装配包路径与新建的证据目录。后一条命令补看宽画幅。默认完整检查使用五个机位各 14 个姿态或灯光时刻。后下使用 Enter、右 Shift、Fn 的可见部分测量，用第二击尚未抵达的 Enter 独占区作为负对照。

~~~powershell
python -B tools/preview/check_qk60he.py --exe "$unpacked/KeycapPet.exe" --pack "$unpacked/assets/keyboards/qk60he" --out "$cache/native"
python -B tools/preview/check_qk60he.py --exe "$unpacked/KeycapPet.exe" --pack "$unpacked/assets/keyboards/qk60he" --out "$cache/large" --width 1260 --views typing front --quick
~~~
