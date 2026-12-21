# GLOVE × Domikey HX-20 R2

桌宠当前提供 [EVO75 阳极灰与 ALPHA-LED](../../keyboards/EVO75/3d/hx20-led/README.md)。该装配包含 48 颗 ALPHA-LED 和 32 颗原配，独立工程附在装配目录。

本目录另收录为早期六套试装制作的 LED Alpha 及所用 NOV、LED-22、BASE-LED 键帽。每组使用 80 颗。kit.json 的 layouts 映射六套装配，keys 是去重的行高、图案及颜色清单。2d/art 与 2d/front 存放可重着色的丝印与二色图案矢量蒙版。3d/model 存放各装配的关灯 GLB，具备独立键位、暗红滤光件与半透内栅。早期试装的独立展示页和工程保存在本地工作区的 outputs/HX20-EVO75。

3d/source 下的脚本为制作记录。复现时将脚本按相对路径放回项目的 work/hx20，在工作区根目录执行。依赖本地归档的原始 B 版 EVO75-basalt-stock.blend、EVO75-Basalt 配列、FBB-French 的 GDI+ 轮廓工具、resvg、Blender 4.5、Python / NumPy / Pillow 和 Node / Sharp。catalog.py 生成清单与投影图，geometry.py 在原装 B 场景中开槽，run.py 在生成的 template.blend 上装配和渲染，exchange/export.py 输出交换模型。材质的颜色常量为线性 sRGB。
