# GLOVE × Domikey HX-20 R2

桌宠当前提供 [EVO75 阳极灰与 ALPHA-LED](../../keyboards/EVO75/3d/hx20-led/README.md)。该装配包含 48 颗 ALPHA-LED 和 32 颗原配，独立工程附在装配目录。

本目录另收录为早期六套试装制作的 LED Alpha 及所用 NOV、LED-22、BASE-LED 键帽。每组使用 80 颗。kit.json 的 layouts 映射六套装配，keys 是去重的行高、图案及颜色清单。2d/art 与 2d/front 存放可重着色的丝印与二色图案矢量蒙版。3d/model 存放各装配的关灯 GLB，具备独立键位、暗红滤光件与半透内栅。早期试装的独立展示页和工程保存在本地工作区的 outputs/HX20-EVO75。

3d/source 下的脚本为制作记录。复现时将脚本按相对路径放回项目的 work/hx20，在工作区根目录执行。依赖本地归档的原始 B 版 EVO75-basalt-stock.blend、EVO75-Basalt 配列、FBB-French 的 GDI+ 轮廓工具、resvg、Blender 4.5、Python / NumPy / Pillow 和 Node / Sharp。catalog.py 生成清单与投影图，geometry.py 在原装 B 场景中开槽，run.py 在生成的 template.blend 上装配和渲染，exchange/export.py 输出交换模型。材质的颜色常量为线性 sRGB。

## ABS 微纹与暗红灯窗

观察装机图 (1).jpg 的透红键侧印、(3).jpg 的暗红侧窗和 (7).png 的亮窗。后两张图同为红色导光区，在原图左上角起算 (341, 327) 与 (968, 632) 的 7 × 7 像素中值分别为 (67, 8, 15) 与 (247, 1, 1)。图片的机位、曝光和键位不同，只用于区分暗滤片、发光芯与白色印字。交换模型保持关灯。Ruby 仍单独混合，Core、Mouth 和半透红键的 Inner、Ribs 保持独立。

在 KeycapPet 项目根目录执行 `python tools/keycaps/special_finish.py hx20` 可为六份现有 GLB 生成 6.4 mm 周期的 ABS 细纹与粗糙度贴图。每次执行旧版 `exchange/export.py` 后再运行一次此命令。丝印和二色图案继续用原图及原 UV，半透红键使用较浅的工具纹。未印字的空格只需要一套微纹坐标。

六组装配已逐张对照原遮罩并用 Blender 4.5.9 重开。合计 480 个键位、474 颗带印字、65 颗有侧印、293 颗有红窗、19 颗半透红键，各项可能重合。以 01 号的 Q 键为例，在相同灯光与曝光的 850 × 455 局部试渲中，侧窗中心 (283, 183) 的 7 × 7 像素中值由 (91, 0, 0) 降至 (43, 0, 1)。换光位检查时，内栅和白点依然可辨。此处检查范围为六份关灯模型。

## 在另一台电脑复核六套 GLB

在已初始化 `library` 子模块的 KeycapPet 根目录运行。检查脚本直接读取本库的 `kit.json`、线性颜色常量和顶面、侧面 SVG，在内存中按原投影重建遮罩并逐像素比对。无需恢复早期制作目录。依赖 Python、NumPy、Pillow 和 Blender 4.5。Windows 版 resvg 随主库提供，其他平台可用 `--resvg` 指定可执行文件。

```powershell
$exchange = "library/keycaps/GLOVE-HX20/3d/source/exchange"
python -B "$exchange/check.py"
blender --factory-startup -b --python-exit-code 5 -P "$exchange/reopen.py"
```

两条命令默认只输出检查结果。可给 `check.py` 追加 `01 02` 只查前两套，或追加 `--out report.json` 保存报告。
