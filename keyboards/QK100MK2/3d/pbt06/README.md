# QK100 Mk2 · 阳极亮银与 PBT 热升华试装

[六视角对照](../../../../../../QK100MK2-PBT/index.html) · [三维装机](../../../../../../QK100MK2-PBT/QK100.html) · [完整套件预览](../../../../../../QK100MK2-PBT/Keycaps.html) · [装配映射](fit.json) · [复核记录](results.json)

保持 [05 版银壳](../silver05/README.md) 和导航列校正后的 100 个键位。两组按原有机位、灯位、曝光和屏幕状态出图。试装留在单独预览，桌宠装配清单维持原状。

| 套装 | 试装选择 | 排好的独立键帽 |
| --- | --- | --- |
| [怪物超新星](../../../../keycaps/Monster-Supernova/) | Color 03 的橙红 Esc、F5–8、数字与退格、Q 行、A 行含 Caps、方向键共 48 颗。另 52 颗来自 Base 01，包括 Z 行、回车、数字区和 1 U Fn。End、Delete、PgUp、PgDn 保留印花并借用同套目标排高。 | [Color 03](assembled/qk100mk2-supernova-color03.glb) |
| [土酱天际线](../../../../keycaps/TUT-Skyline/) | 主配列保留 Exit、Arrival、Departure 和蓝色斜向分区。End、Delete、PgUp、PgDn 选同排 COMM、CHKL、INFO、CDU，Fn 选 1 U 增补。 | [天际线](assembled/qk100mk2-skyline.glb) |

## 材质

材质按用户指明的 PBT 热升华制作。字样与底色共享一个表面，嵌入的微法线与粗糙度分别覆盖顶面和裙边。使用已有的 3.2 mm 周期微纹理，金属度 0、无清漆、粗糙度系数 0.565、法线系数 0.59、KHR_materials_specular 反射系数 0.315。外部查看器忽略该扩展时，深色键的高光可能偏白。

对照配列图无字区域，在打字、俯视与前斜三个机位测试四组反射和漫反射强度，再把结果写入 GLB 配方及键帽色表并重渲。打字视角下 Color 03 深棕的抽样中位数由 #6C5651 变为 #573D35，中蓝由 #4D8ACD 变为 #2B76BB。原图同区域大致为 #563A2F、#2979BE。图像 sRGB 值只用来比较本次外观。印刷细节、微粒和帽形按图拟合，实物排高、色度和光学参数未经测量。

## 复验

按 [键帽导出说明](../../../../../docs/keycap-restoration.md) 准备依赖。需为两个套件明确选择各自的 3d/finish.json。以下示例从 KeycapPet 目录运行，预先设置 NODE_PATH、KEYCAPPET_BROWSER 和 esbuild 可执行路径 $es。$u 指向空的工作目录，$out 是输出目录。

```powershell
$h = "library/keyboards/QK100MK2/3d"
$m = "$h/pbt06"
New-Item -Type Directory -Force -Path $u,$out
node "$m/finish.cjs"
$models = @()
foreach ($name in "Monster-Supernova","TUT-Skyline") {
    $a = "library/keycaps/$name"
    python -B "$a/build_kit.py"
    python -B tools/keycaps/build.py "$a/kit.json" --paint "$a/3d/finish.json" --out "$a/3d/model"
    $models += "$a/3d/model/$($name.ToLowerInvariant()).glb"
}
python -B tools/keycaps/verify.py @models --resvg vendor/resvg/resvg.exe | Set-Content "$u/verify.jsonl" -Encoding utf8
python -B tools/keycaps/preview.py @models --esbuild $es --output "$out/Keycaps.html" --title "怪物超新星与土酱天际线 · PBT 热升华"
node tools/keycaps/review.cjs "$out/Keycaps.html" "$u/review"
python -B "$m/fit.py"
python -B "$m/mounted.py"
node "$h/hardcourt/build.cjs" "$out/QK100.html" pbt
node "$h/hardcourt/render.cjs" "$out/QK100.html" nova skyline
node "$m/exercise.cjs" "$out/QK100.html" $u
node "$m/compare.cjs" $out $u
node "$m/probe.cjs" "$out/QK100.html" "$u/second.json"
```

本轮首版与四档灯光响应试验保存在工作目录 work/qk100/pbt06 的 pass1 和 trial.json。运行 `node "$m/probe.cjs" "$u/pass1/QK100.html" "$u/trial.json" trial` 可重新测量旧版。保留试验基线时，运行 `python -B "$m/package.py" $u $out` 核对每颗装机几何、嵌入印花、模型哈希和按压结果并生成压缩包。