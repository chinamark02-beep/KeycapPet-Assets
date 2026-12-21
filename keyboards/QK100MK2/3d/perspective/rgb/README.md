# QK100 Mk2 透视机位灯效

四种装配沿用 [1.9.0 的逐键灯光参数](../../runtime/rgb/README.md)。原配草莓粉、海蓝和亮银都采用不透光的键帽。安可拉的灯保留金属漆侧面的反光衰减。每颗键的发光中心向使用者偏移 4.72 mm，涟漪按键心间的曼哈顿距离以 810 mm/s 传播。这些数值供桌宠演示，未经实机测光标定。点阵、屏幕、声律灯和触控面由面板独立处理。

## 投影与遮挡

输入相机文件中的 `matrix` 把毫米坐标 `[x,y,z,1]` 投影成齐次像素坐标 `[u·w,v·w,w]`。仅正俯视允许使用正交投影。打字、前斜、左斜和背面都要保留透视除法。每个像素按中心点反求射线与实际表面的交点。近平行且无法求交的射线不分配光源。

| 来源 | 通道和用途 |
| --- | --- |
| plate.png | R 标记固定键井、开关等可受光区域，G 编码世界高度 `(z+10)×12`。相机文件用 `plateHeight` 标出格式。先排除外壳和面板，再从可见表面求最近灯心。 |
| mask.png | R 按同一比例编码键帽局部高度，G 编码 `(1−法线Z)×110`，B 标出移动轴芯。反投影时扣除当前档位乘 0.6 mm 的行程。 |
| led-plate.png | R 存储从 1 开始的灯号，G 存储权重。原生合成器仅按最近像素读取灯号。 |
| led-atlas.png | 与按键图集同尺寸的灰度权重。行程图集决定遮挡，RGB 不改变透明轮廓。 |

`light.json` 保存在对应机位的采集目录。它记录源文件和成品摘要，以及各档实心键帽像素反投影后落在预期键帽边界外的样本数。检查为低机位抗锯齿和高度量化留 2 mm 余量，用于定位相机、图集或行程数据错配。

## 从采集结果重建

在仓库根目录执行。输入来自 `capture/<装配>/<机位>`。输出写入同级的 `builds/<装配>/baked`，避免覆盖已发布版本。

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHONPATH=(Resolve-Path work/qk-hybrid/deps).Path
$root='work/qk100/perspective'
$scripts='outputs/KeycapPet/library/keyboards/QK100MK2/3d/perspective/rgb'
& $qkPython -B "$scripts/test_projection.py"
foreach ($group in 'stock-pink','ancore-light','stock-blue','stock-silver') {
    & $qkPython -B "$scripts/led.py" "$root/capture" $group
    if ($LASTEXITCODE) { throw $group }
}
```

## 原生合成器验证

在安装包解压目录下使用客户端的 `--self-test-view`，不启动键盘钩子。默认输出 640 和 1010 像素宽度的帧，逐机位检查双键触发、波前到达、按下、回弹、静止与完全消退。背面若完全遮住灯层，检查所有同姿态画面是否完全一致。三色对照图按同一排固定机位、按键状态和时刻。

```powershell
$exe="$verified/KeycapPet.exe"
$packs="$verified/assets/keyboards"
foreach ($group in 'stock-pink','ancore-light','stock-blue','stock-silver') {
    $id=$group.Replace('stock-','')
    & $qkPython -B "$scripts/check.py" "$root/rgb/packed" --exe $exe --group $group --pack "$packs/qk100mk2-$id"
    if ($LASTEXITCODE) { throw $group }
}
node "$scripts/sheet.cjs" $exe "$root/rgb" $packs
```
