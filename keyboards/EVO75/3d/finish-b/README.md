# EVO75 初代 · 阳极六色 B 版

打开 Compare.html 选择原装或局部混搭，切换左前与打字视角。分屏时可拖动图中分界线。移动文件时请保留 images 文件夹。

## Blender 工程

blend 文件夹有 15 个已打包贴图的 Blender 4.5.9 工程。第 1 帧是 Kick75 统一左前透视，第 2 帧是打字视角。切换时间轴标记可查看其他 8 个机位。对齐 B 参考图时用 match 机位并按 check 中的相机记录设定画幅，默认画幅按左前透视保存。

| 文件名中的配色 | 外壳 |
| --- | --- |
| ice | 冰蓝 |
| sage | 浅绿 |
| light | 暖银 |
| gold | 砂金 |
| basalt | 阳极灰 |
| tyrian | 阳极紫 |

配色名后带 -stock 为原装，配色后无后缀为橡皮管整套。以下三组均以对应配色的原装键帽为基础。

- EVO75-ice-hose 和 EVO75-sage-hose 各替换 13 颗。F1 到 F4 为绿、粉、紫、蓝四颗图案键，另换 Caps Lock、Enter、双 Shift、左 Ctrl、左 Win、双 Alt、Fn。保留原装 Esc。
- EVO75-ice-skyline 替换 21 颗深蓝和 11 颗浅蓝键。白底蓝字键不参与替换。check/mixes.json 记录了全部键位。

## 材质与校验

上壳和底壳使用独立的阳极铝材质，微表面纹理随三维位置变化。对照用户选定的 B 版调节材料和摄影棚反射，保留原有模型、按键位置与图案。六色同一配色的不同搭配共享材质参数和灯光配置。

CompareB.png 左侧为 B，右侧为本次 Cycles 直出。以橡皮管全套为参照，按两种机位在顶框、前唇、前壁、侧壁各取 21 个小区的 RGB 中位数。共 1008 个取样区，与 B 的平均绝对通道差由 30.75 降至 8.27（0–255）。这是图片对照，无法代替实物色卡与受控光源下的测量。

check 中包含各场景材质参数、相机、图像抽样记录、混搭键位与工程回读结果。六款原装套件外壳已应用到 [1.12.2 桌宠](native/README.md)。试装组合仅保留在离线预览里。

## 本地复现

从项目根目录运行。依赖已有的 EVO75 资产、Blender 4.5、带 NumPy 与 Pillow 的 Python、带 sharp 与 @napi-rs/canvas 的 Node。prepare.py 仅重建 work 下的输入文件。保留原工程时可为 build.py 指定新的输出文件夹，默认交付目录为 outputs/EVO75-Finish-B。

    $fp = 'outputs/KeycapPet/library/keyboards/EVO75/3d/finish-b'
    $fo = 'outputs/EVO75-Finish-B'
    $ids = (python -B "$fp/prepare.py" | Select-Object -Last 1)
    blender -b --factory-startup --python-exit-code 2 --python "$fp/build.py" -- "$fo" "$ids" proof 2240 26
    python -B "$fp/metrics.py" "$fo/images" "$fo/check/metrics.json"
    python -B "$fp/verify.py"
    blender -b --factory-startup --python-exit-code 2 --python "$fp/reopen.py" -- "$fo" "$fp/catalog.json"
    node "$fp/proofs.cjs"

coatings.py 保存线性 RGB 与表面参数，stage.py 保存反射板布置，build.py 通过共用的 series/studio.py 构建工程。可用逗号分隔的系列名替换 ids，或用 left,typing 指定只渲染两个机位。验证与总览按完整清单执行。
