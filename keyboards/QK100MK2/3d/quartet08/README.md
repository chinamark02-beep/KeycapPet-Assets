# QK100 Mk2 × 飞鸟、可尔必思

阳极银和海蓝分别装入两套主配色，均含本套数字区，试装共用锁定机位、灯位和曝光。左前斜视沿用 Kick75 基准，相对桌面方位 −31.78°、俯角 49°，局部横滚 +20°。另附打字、右前方、正交俯视及字母、回车、导航、数字区四张近照。打开 index.html 可并排比较，选择图片可放大并保持机位换壳、换帽。QK100.html 提供离线旋转与试敲。

| 来源 | 试装内容 | 选择 |
| --- | --- | --- |
| 土酱飞鸟 | 100 键 | 奶白、浅杏、浅蓝和天蓝，主配采用飞鸟五线谱回车、蓝色 Shift 及双色数字键 |
| PBTFans 可尔必思 | 100 键 | 采用 Base 及 Numpad 主配，浅蓝 Shift、深蓝回车、蓝色假名、深蓝运算符和方向键 |

两套都使用同套件内与布局行高一致的 End、Delete、PageUp、PageDown 和 1 U Fn。装配采用上轮 PBT 哑光细纹拟合，不含透明增补或红色替换键。材质为视觉推断，未实测商品的色卡、成分和成型工艺。

压缩包中的两个 GLB 是按 QK100 Mk2 的 100 个轴心放置的键帽。银壳与蓝壳采用同一套轴心坐标，所以每套键帽仅保存一份，机身可在离线三维页查看。完整套装另见素材库 TUT-Flying-Bird 和 PBTFans-Calkis 的 3d/model 目录。

## 验收与复拍

fit.json 记录键码、来源、行号和底色。sources.json 记录原始文件和模型摘要。checks.json 记录四种试装的壳体颜色、材质、行程、回弹、逐机位投影矩阵、实际灯位、键面取样与文件哈希。每个装配键体展开三角面索引后与原始库 GLB 核对顶点、法线与印花 UV。每套 99 份 SVG 与嵌入印花复核，6.25 U 空格无印花。

以下命令从 KeycapPet 仓库根目录执行。设置 NODE_PATH 与 KEYCAPPET_BROWSER，使用已有 Three.js、esbuild、Playwright、Sharp、NumPy、Pillow 和 resvg。指定两个空目录存放离线交付物与过程文件。整个流程不安装程序或改动应用菜单。

~~~powershell
$t = "library/keyboards/QK100MK2/3d/quartet08"
$r = "artifacts/qk100-quartet"
$w = "artifacts/qk100-quartet-checks"
New-Item -ItemType Directory -Path $r,$w -Force | Out-Null
python -B "$t/fit.py"
node "$t/build.cjs" "$r/QK100.html"
node "$t/render.cjs" "$r/QK100.html"
node "$t/exercise.cjs" "$r/QK100.html" $w
node "$t/gallery.cjs" $r $w
python -B "$t/audit.py" $w $r
~~~
