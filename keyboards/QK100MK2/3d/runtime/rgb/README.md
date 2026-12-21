# QK100 Mk2 逐键灯光

[轴体近照](../../../originals/official/29.jpg)可见浅色定位板与乳白开关。[原配](../../../originals/official/12.jpg)和[安可拉的灯](../../../../../keycaps/Ancore-Light/README.md)均按不透光键面处理，金属漆键帽的反光较窄。键盘灯只作用在键井、轴体和键帽下沿。5 × 5 点阵、交互屏、声律灯与触控面由面板层独立绘制。

没有同机型测色录像，以下参数仅用于桌宠演示。以 415.05 mm 宽度布置一条色带，周期 3.2 秒。从真实键心向前偏 4.72 mm 近似发光区。涟漪按键心曼哈顿距离以每秒 810 mm 扩散，24 ms 起亮、57 ms 保持、205 ms 衰减。两套装配共享灯心位置、速度与时钟。

## 从源图集重建

保留各机位导出的 camera.json、plate.png 和 mask.png。每一套装配都要单独烘焙。相机以毫米为单位，投影至 1680 × 720 画布。固定层按机件覆盖率过滤，画布红通道保留一基灯号，绿通道是权重。运动层通过七档行程的局部高度、法向与轴芯标记反投影。遮挡和透明度由原生合成器按每帧实际按键覆盖处理。每个视角的 light.json 记录配对源文件和成品摘要。

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHONPATH=(Resolve-Path work/qk-hybrid/deps).Path
$r='work/qk100/runtime'
$s='outputs/KeycapPet/library/keyboards/QK100MK2/3d/runtime/rgb'
foreach ($g in 'stock-pink','ancore-light') {
    & $qkPython -B "$s/led.py" $r $g
}
```

## 对装配包做离线检查

Windows 原生客户端的 --self-test-view 导出结果无需启动桌宠或安装键盘钩子。每个机位按静止键帽下沿的可见权重，选左右分离的两键。按实际传播时间检查远端在波前到达之前、之后的变化。另测双键触发、松开、组合键下压、两个常驻时刻和完全消退，比较同姿态透明轮廓。两个尺寸总计 150 帧，每个机位另存 events.json。

```powershell
$d='work/qk100/verified190'
$exe="$d/KeycapPet.exe"
$base="$d/assets/keyboards"
foreach ($g in 'stock-pink','ancore-light') {
    $id=$g.Replace('stock-pink','pink')
    & $qkPython -B "$s/check.py" "$r/rgb/packed" --exe $exe --group $g --pack "$base/qk100mk2-$id"
}
node "$s/sheet.cjs" $exe "$r/rgb/packed" "$base/qk100mk2-pink" "$base/qk100mk2-ancore-light"
```
