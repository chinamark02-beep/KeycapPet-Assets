# QK100 Mk2 阳极银 × 土酱

四款试装共用当前 QK100 Mk2 机身与银色表面、光源和曝光。使用已入库的逐键印花及行剖面，保持键距、导航列、三区面板、开关和 3.6 mm 模拟行程。试装采用上轮 PBT 热升华的哑光、零金属度和无清漆参数。光学参数仅用于展示，未实测这三款商品的材质。

| 模型 | 试装键数 | 处理 |
| --- | ---: | --- |
| qk100mk2-admin | 100 | 主配列使用黄色双回车和方向键，右侧系统键采用 Menu，Fn 采用 1 U 增补 |
| qk100mk2-hard | 100 | 主配列采用蓝空格、白箭头、荧光绿 Esc 与回车。End、Delete、PageUp、PageDown 保留原印花，分别借用同套匹配排高的 1 U 键体，属于虚拟适配 |
| qk100mk2-taro-a | 83 | Alpha-A 渐变字母区、共用 Mod、主配列空格 |
| qk100mk2-taro-b | 83 | Alpha-B 对称拼色，R 和 O 使用蓝紫色，共用 Mod 和该套空格 |

芋泥啵啵两张配列表没有提供数字区。交互预览及比较图均装回亮银原配的 17 颗数字键。压缩包内 GLB 只有本次更换的键帽，芋泥两个文件各 83 颗，未把原配数字键计入套装。模型采用 glTF 米制，按板上轴心排列。实际使用仍应核对增补、行高和卫星轴。

## 验证与复现

fit.json 记录开关位置、印花、行剖面与来源。sources.json 对照用户提供的原始配列表。checks.json 记录独立读取 GLB 的结果、各键按压与恢复，以及交付图像摘要。四份 GLB 中 366 个节点有 363 份印花，另有 3 颗无字空格。印花和几何分别与库内 SVG 和对应原始 GLB 核对。左前使用工程的 Kick75 共享预设，按投影反查方位角 −31.78°、俯角 49°、横滚 +20°。

以下命令从 KeycapPet 仓库根目录执行。设置 NODE_PATH 与 KEYCAPPET_BROWSER，使用已有 Three.js、esbuild、Playwright、Sharp、NumPy、Pillow 和 resvg。指定两个空目录存放离线交付物与过程文件。整个流程不安装程序或改动应用菜单。

~~~powershell
$t = "library/keyboards/QK100MK2/3d/trio07"
$r = "artifacts/qk100-trio"
$w = "artifacts/qk100-trio-checks"
New-Item -ItemType Directory -Path $r,$w -Force | Out-Null
python -B "$t/fit.py"
node "$t/build.cjs" "$r/QK100.html"
node "$t/render.cjs" "$r/QK100.html"
node "$t/exercise.cjs" "$r/QK100.html" $w
node "$t/gallery.cjs" $r $w
python -B "$t/audit.py" $w $r
~~~
