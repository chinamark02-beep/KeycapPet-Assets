# EVO80 阳极猩红与安可拉的灯

本目录在 [remaster](../remaster/README.md) 上复建两个可编辑的 Cycles 场景。沿用桌宠 5 个相机。独立键帽模型、印花与配方保存在 [Ancore-Light](../../../../keycaps/Ancore-Light/README.md)。这里没有更换安装版的逐键动画缓存。

## 参照和几何

- [Qwertykeys 产品页](https://www.qwertykeys.com/products/evo80?variant=67806033051891)与 [EW80.05 工艺卡及同色实拍](../../originals/scarlet-study/README.md)用于核对红壳、后部轮廓和配重。220 目喷砂阳极红壳在大面上形成宽过渡，滚边保留较窄亮线。浅香槟阳极电池仓、两片喷涂配重、拉丝灯条各用独立材质。暖铜仅指外观色，内芯基材没有据此推定。
- [近法向底照](../../originals/scarlet-study/back.jpg)中短配重在左，V 尖朝空格键。原先只从局部辨认文字，丢失了整板方向。此次结合[铭牌近照](../../originals/scarlet-study/back-badge.jpg)旋转底牌并向前移 3.75 mm。后脚垫原先有约 0.58 mm 伸出内芯，新版留有约 3.09 mm。原模型的两个斜梁尖端落在 X 约 −3 和 −98 mm，整板照片对应约 −16 和 −81 mm。在 Z 为 −5、−10、−15、−25、−30 mm 的截面上，分隔带投影宽度平均绝对偏差从 9.93 降至 1.25 mm。此为照片拟合差值，不能用作加工公差。
- [后角侧面](../../originals/scarlet-study/shoulder.jpg)和[接口照](../../originals/scarlet-study/rear-port.jpg)用于反查。保留原壳体外圈与 USB 基准，修正内芯圆角、脚垫和相邻曲线。导航窗右侧为独立圆形散射片，四个耳槽在金属件上。见[分区反绘](../remaster/sections.png)和[网格报告](../remaster/remaster-mesh.json)。
- [安可拉的灯补图](../../../../keycaps/Ancore-Light/originals/SOURCES.md)中的 Lotus 仅作键帽参照。机主混搭保留 33 颗浅色哑光 PBT、54 颗金属漆和一颗通体镀金、偏心凸螺旋 Esc。独立套装全部采用金属漆。整套装机用[88 键选择表](ancore-light.json)，主题吊灯补 F13，拱门移至右 Win，右 Shift 为 2.75u。不同套件共用相同的原厂高度 CAD。
- 形状和配色按公开照片估算。未对实物做光谱、壁厚或表面轮廓测量。少量主题人物、灯形和字形以已有矢量轮廓近似。所有图像均由三维场景渲染，照片只用于比对。

## 复建

在仓库根目录运行。需要项目的 Three.js、esbuild、Playwright Core、可用的 Chromium 内核浏览器和 Blender 4.5。按本机环境设置 NODE_PATH、ESBUILD 和 KEYCAPPET_BROWSER。材料检查另需 Python、NumPy 和 Pillow。要重新构建独立 GLB，先按[键帽说明](../../../../keycaps/Ancore-Light/README.md)验证 174 颗键帽、24 种帽形和 167 份印花。

```powershell
$source = "work/scarlet/input"
$dest = "work/scarlet/shots"
$studio = "library/keyboards/EVO80/3d/scarlet"
node src/three/duo/author.cjs $source EVO80 remaster typing,left,front,rear,top,glb
$base = "$source/EVO80"
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Ancore left,detail,escape 2352 19 save
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Ancore typing,front,top,rear,bottom,hero 1680 12
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Owner left,rear,escape 2100 16 save
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Owner typing,front,top,detail,bottom,hero 1680 11
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Ancore typing 1680 12 sweep
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Ancore typing 1680 12 "press=Digit6,KeyW,KeyD,Space,ArrowUp"
blender -b --factory-startup --python-exit-code 2 -P "$studio/check.py" -- $base "$dest/Owner.blend" "$dest/Ancore.blend" "$dest/validation.json"
```

若要复算同灯位对照，将 5a776ba 的原套装 GLB 放到独立目录，通过最后一个参数传入文件路径。该选项只替换所选键帽并保留原始 glTF 着色。整机旧版对照另用旧模型和当时的 `src/three/duo/studio.py`，机位与本轮一致。

```powershell
blender -b --factory-startup --python-exit-code 2 -P "$studio/shoot.py" -- $base $dest Ancore left,detail 1680 11 "control=work/scarlet/old/ancore-light.glb"
Copy-Item -LiteralPath "$base/camera.json" -Destination $dest
python "$studio/measure.py" $dest
```

## 棚灯与检查

毫米制导入 EVO80 后，将独立帽体的米制局部顶点放大 1000 倍，清除套件总表位移。7° 只由各键原来的安装节点提供。切换 Blender 时间轴第 1 至 9 帧依次为打字、左前、前斜、后下、正交俯视、底面、导航特写、Esc 特写和右前高位。底面与后下视会隐藏地面、启用底灯及透明底。渲染输出相对工程目录，贴图全部打包。

固定曝光 −0.16 EV，AgX Medium High Contrast。首轮亮带宽而发白，第二轮减弱主光镜面反射，用场景中的渐变反光板塑造弧面。随后为清漆下的漆膜与喷砂面分别添加尺度固定的微结构，分离套装印墨响应。灰褐色键在左斜视容易受亮板影响，最后在右上方补暗板，检查 Print、Pg Up 的白字。高光随曲面、灯位和镜头改变，图例纹理中没有画入固定光斑。

`check.py` 重新读入两份 .blend，对照机身 137 个网格、每个轴位、按压方向、帽体顶点、图例、浮雕、相机和贴图。对照模型故意把 A 键挪动 0.01 mm 会触发失败。`measure.py` 按导出的相机坐标在数字行各取五个小区域。将一块反光板右移 135 mm 后比较亮度变化，并用重复整行和冻结反光板两个错误样本复查检测。8 位码值只对同一光照试验有意义，不能当成色差或还原率。

## 导出桌宠的五个机位

用本次封存的两份工程，分别为机主混搭和安可拉的灯导出独立动画。每份的按键顺序均按代码排序，导出时用代码关联布局。生成前准备新的缓存目录和候选目录，切换工程或光照后不要沿用旧缓存。同一次导出中断时可以使用同一缓存继续。

从仓库根目录运行下列 PowerShell 命令。预先将 $blender 指向 Blender 4.5 的可执行文件，$studio 指向含 Owner.blend 和 Ancore.blend 的文件夹，$cache 和 $candidate 指向两个不同的绝对目录。另需 Python、NumPy、Pillow 和 Windows 自带的 .NET Framework 编译器。

~~~powershell
$scarlet = (Resolve-Path 'library/keyboards/EVO80/3d/scarlet').Path
foreach ($stage in @('plates','caps')) {
    foreach ($edition in @('Owner','Ancore')) {
        & $blender -b (Join-Path $studio "$edition.blend") --python-exit-code 37 -P (Join-Path $scarlet 'capture.py') -- (Join-Path $cache $edition) $stage
        if ($LASTEXITCODE) { throw "Cycles failed for $edition $stage" }
    }
    if ($stage -eq 'plates') {
        python -B "$scarlet/bake.py" depth $cache
        if ($LASTEXITCODE) { throw 'Depth failed' }
    }
}
python -B "$scarlet/bake.py" bake $cache $candidate
~~~

- 摄影棚原工程随时间轴切换地面和透明胶片。桌宠导出仅在内存中解除场景胶片的动画，保留相机、灯具与材质。四周透明度异常时可用 cases 阶段单独补底图，原始投影不变。
- 固定 1680 × 720，相邻行程相差 3.5 / 6 mm。沿轴体局部负 Z 方向拍七档。复用 QK60HE 的三角形光栅算法，编译时只在缓存副本中将键数改为 88。按 3 × 3 子像素计算每个键被机身遮挡后的独立轮廓，以及与其他键同时出现时的可见面积。按接触区域的前后关系安排合成顺序。
- 同一行程下，投影不相交的键可以在一次 Cycles 渲染中一起拍摄。保持其他键和壳体在反射光路中。独立掩码决定最终透明度，颜色来自对应行程的镜头。后斜视中部分键下沉后完全隐藏，保留空帧。
- 先排图集，再写坐标。回读每帧的坐标与透明通道，对照独立投影。候选结果在 owner-mix/baked 和 ancore-light/baked 中，确认无误后分别接入 EVO80 的 3d/builds 同名目录。两套按压反馈均由原生程序合成，不在图集里提前着色。
- 安装前用解包后的程序复核静止画面、三种反馈、每个行程、组合键逐个释放和透明边缘。与同机位的棚拍渲染在共同不透明区域比较 RGB 平均绝对差。它反映桌宠合成与定稿渲染的一致性，不能用来推断实物还原百分比。
