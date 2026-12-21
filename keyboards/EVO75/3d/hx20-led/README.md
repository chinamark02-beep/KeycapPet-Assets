# EVO75 阳极灰与 GLOVE HX20 ALPHA-LED

桌宠组合 `evo75-basalt-hx20-alpha` 保留 32 颗原配，换入 48 颗 ALPHA-LED。6.25u 空格和 1.5u 反斜杠不带红窗。46 个导光窗随键移动，80 个轴下光源固定，关灯和常亮红光共用一份布局、深度顺序和七段行程。后斜机位只有后排 14 颗键帽部分可见。装配不使用 NOV 或 LED-22。

## 重新生成

日常打包由 `tools/build.py` 直接读取相邻 `builds/basalt-hx20-alpha`，无需安装 Blender。`HX20-D.blend` 已内嵌 115 张贴图。重新生成图层时，在包含 `outputs/KeycapPet` 的工作区根目录操作。使用 Blender 4.5 和带 sharp 的 Node 环境。先为此次渲染使用空的 `work/relred/layers` 目录，渲染脚本会跳过已存在的图层。

```powershell
$recipe = "outputs/KeycapPet/library/keyboards/EVO75/3d/hx20-led"
blender -b outputs/KeycapPet/library/keyboards/EVO75/3d/hx20-led/HX20-D.blend --python-exit-code 2 -P "$recipe/bake.py"
node "$recipe/compile.cjs"
```

外壳与分组键帽分别渲染，隐藏对象仍参与遮挡和间接照明。五个相机来自 `finish-b/native/cameras.json`。每个视角的 registration 文件保存互不遮挡的按键组、按压投影位移和相对深度增量。更换机位或键帽外形时需要从新投影重新计算这些参数。按压时对静止图层做透视采样，使用原版同轮廓键帽的逐帧透明度。开关灯的两个图集必须严格共用像素坐标。

## 验收

用程序的 `--self-test-view` 检查五个机位。分别渲染关灯、常亮红光、常亮红光经过 59.47 秒和多键按下。静止时两张红光图应逐像素相同，关灯时红窗转暗，键帽松开后恢复。用 `VectorSmokeTest.exe unshown-red` 验证菜单、停止空闲刷新以及重启恢复。桌宠使用透明背景。环境光展示图单独渲染。
