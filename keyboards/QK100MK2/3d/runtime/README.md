# QK100 Mk2 · KeycapPet 1.9.0

两套装配分别取自 [草莓粉 03](../edition3/NOTES.md) 和 [安可拉的灯](../trylight/README.md)。相机、外壳及按压基准共用，行程贴图、点阵和 RGB 按各自装配在固定视角重新投影。原机图案来源见 [第三方说明](../../../../../THIRD-PARTY.md)。

打开交互版生成的离线 HTML 后，bake.cjs 使用原页面的 WebGL 渲染器，固定动画时钟和机位，去掉地面。在保留整机静止阴影的情况下为各组不重合键分别画七档行程，每颗键的帽、主轴芯和卫星轴芯同时下移。壳体与固定轴座写入深度。原生合成层使用同机位的 ID 图判断前后次序。遮挡轮廓的抗锯齿、静止阴影与实时 WebGL 动态阴影会有细微差异。

投影使用毫米。X 朝右，负 Y 朝使用者，Z 朝上。camera.json 中的 matrix 直接乘世界坐标 [x, y, z, 1] 得画布像素坐标。plate.png 标出可见硬件。mask.png 和行程图集配对，R 是局部高度加 10 后乘 12，G 是 1 减局部法线 Z 后乘 110，B 标出独立滑芯。RGB 在上面投影逐键灯位。光效为拟合，未经对应实物影片标定。

每个机位的 panel.png 有 53 个图块。程序在固定底图和运动键帽之间覆盖点阵，松开最后一个触发键后恢复静止图案。彩屏和音量区域在原生桌宠里保持静态，交互演示在浏览器中提供。Fn 通常由固件读取。

## 工作区复现

在工作区根目录运行。先备份要保留的图集，重新导出时会在原位置写入文件。两份 HTML 和相应模型代码需保持同版。准备好 Chromium、Playwright、NumPy、SciPy、OpenCV、Pillow 以及项目内的 Windows 构建环境。

```powershell
. ./work/qk-finishing/environment.ps1
$env:PYTHON=$qkPython
$lib='outputs/KeycapPet/library/keyboards/QK100MK2/3d'
$raw='work/qk100/runtime'
foreach($group in 'stock-pink','ancore-light'){
  node "$lib/runtime/bake.cjs" $group $raw
  if($LASTEXITCODE){throw $group}
  & $qkPython -B "$lib/runtime/rgb/led.py" $raw $group
  if($LASTEXITCODE){throw $group}
}
$unpacked="work/qk100/recheck-$([guid]::NewGuid())"
& $qkPython -B outputs/KeycapPet/tools/build.py --verified-out $unpacked
if($LASTEXITCODE){throw 'Build failed'}
$exe="$unpacked/KeycapPet.exe"
$keys="$unpacked/assets/keyboards"
& $qkPython -B "$lib/runtime/rgb/check.py" "$raw/recheck" --exe $exe --group stock-pink --pack "$keys/qk100mk2-pink"
& $qkPython -B "$lib/runtime/rgb/check.py" "$raw/recheck" --exe $exe --group ancore-light --pack "$keys/qk100mk2-ancore-light"
node "$lib/runtime/rgb/sheet.cjs" $exe "$raw/recheck" "$keys/qk100mk2-pink" "$keys/qk100mk2-ancore-light"
```

1.9.0 的校验涵盖安装器内嵌 MSI、实际文件哈希、六套装配自检、两套新装配五个机位、三档宽度点阵回显及复位，以及灯光响应。详见 [打包记录](../../../../../../../work/qk100/runtime/package-qa.json)。测试使用隔离解包的程序，未在机主系统上执行安装或升级。