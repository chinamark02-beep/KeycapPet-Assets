# EVO75S 星空灰 · 重建顺序

从当前目录执行，Node 环境需 three、esbuild、playwright、@napi-rs/canvas。KEYCAPPET_BROWSER 指定 Chrome。Python 需 cadquery-ocp、NumPy、SciPy 和 Pillow。使用 Blender 4.5.9，渲染预设为 OptiX。先按键帽目录 README 构建原配与对空六课。参数和估算范围见 ../../MEASUREMENTS.md。

```powershell
python -B ../model/case.py
python -B ../model/section.py
python -B fit.py
node build.cjs
node proof.cjs stock glb section6 glb insignia glb stock typing,1320,633 front,1200,633 star,900,570 guide,840,565 bottom,1390,668 ui top,1460,670 south,1400,300 north,1400,300 sideL,960,385 sideR,960,385 nw,720,470 ne,720,470 sw,720,470 se,720,470 keybed,1400,670 front,1300,686,depth front,1300,686,normals front,1300,686,anatomy overlook,1050,825
blender -b --factory-startup --python-exit-code 1 --python studio.py -- StarGrey final overlook front typing left star guide legend rear bottom port top
blender -b --factory-startup --python-exit-code 1 --python studio.py -- Section6 final common
blender -b --factory-startup --python-exit-code 1 --python studio.py -- Section6 final front typing left overlook
blender -b --factory-startup --python-exit-code 1 --python studio.py -- Insignia final front typing guide
python -B ../model/audit.py
python -B check.py
python -B tone.py
node compare.cjs
node boards.cjs
blender -b --factory-startup ../../../../../../EVO75S-StarGrey/EVO75S-StarGrey.blend --python-exit-code 1 --python reopen.py
```

boards.cjs 另读 EVO75-Grey 与 EVO75-Basalt-04 的前斜图。检查记录见 review/report.json。records.py 记录本轮两款的目视结论和指标，模型改动后须重新目检。原始尝试 sa 为灯窗与配重，sb 修正镜面刻线，sc 在商品角度发现前梁明暗顺序反转，sd 至 sg 调整顶灯、前方反射和白键层次。色差证据见 review/tone.json，三处图像定位点见 review/registration.json。
