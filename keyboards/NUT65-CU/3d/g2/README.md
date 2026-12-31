# NUT65 CU · 阳极红 G2

两个独立的 Blender 4.5 工程均内嵌贴图。时间线 1–5 依次切换左前斜、打字、前斜、俯视和后斜。正式装配使用透明背景、同一机身和固定灯光，无桌面或实拍素材。前灯槽保持关闭。

| 工程 | 装配编号 | 键帽明细 | 模式 |
| --- | --- | --- | --- |
| [Ancore](Ancore.blend) | nut65cu-ancore-light | [安可拉的灯 67 颗](ancore-light.json)，含 10 颗个性键 | 3D |
| [Owner](Owner.blend) | nut65cu | [U’re 夏日 67 颗](../../../../keycaps/NUT65-CU-Owner-Set/assembly-source.json)，含 63 颗基础和 4 颗扩展 | 2D、3D |

## 机身

[维咖规格表](https://urx.co.in/products/nut-65-cu-aluminium-copper-custom-mechanical-keyboard)给出的尺寸约 314 × 113 mm，前高 19.5 mm，后高 36.3 mm。G2 的水平包围盒约 314 × 113.02 mm，顶面倒角内侧离桌约 19.59 和 36.21 mm。外壳斜度取决于高度差。侧面楔形黄铜底、前框和小圆角参考[产品图](https://cdn.shopify.com/s/files/1/0752/8582/3727/files/07.jpg?v=1769446274)、[装机照](https://linux.do/t/topic/2753534)与[低机位实拍](https://www.bilibili.com/video/BV1yUMH6tEH5/)。深色长槽内有四段独立的散光窗。红框模拟 220 目阳极，漆层权重为零，粗糙度随微纹理变化。尺寸、表面和颜色为外观拟合，未经实测。

## 重烘焙

在初始化素材子模块的 KeycapPet 主库中运行。依赖 Blender 4.5、Python、NumPy、Pillow 和 Windows .NET Framework 的 csc。将 $blender 设为可执行文件路径，$cache 和 $candidate 设为两个新的绝对路径。使用 NVIDIA OptiX 时，可在每条 Blender 指令末尾加上 `--cycles-device OPTIX`。

~~~powershell
$g2 = Resolve-Path library/keyboards/NUT65-CU/3d/g2
foreach ($op in @('plates','caps')) {
    foreach ($edition in @('Ancore','Owner')) {
        & $blender --factory-startup -b "$g2/$edition.blend" --python-exit-code 5 -P "$g2/capture.py" -- "$cache/$edition" $op
        if ($LASTEXITCODE) { throw 'Render failed' }
    }
    if ($op -eq 'plates') {
        python -B "$g2/bake.py" depth $cache
        if ($LASTEXITCODE) { throw 'Depth failed' }
    }
}
python -B "$g2/bake.py" bake $cache $candidate
~~~

复用 EVO80 的逐键分组拍摄和 QK60 HE 深度计算，按 NUT65 CU 的 67 个键位和本地轴向 3.6 mm 键程生成七档。后斜视仅有 15 颗能露出，完全遮挡的键保留空帧。切换机位复查灯槽、后侧接口和脚垫，核准透明边缘与组合键回弹后再替换 builds 内对应目录。发布包只取布局、渲染成品和许可，不打包工程。
