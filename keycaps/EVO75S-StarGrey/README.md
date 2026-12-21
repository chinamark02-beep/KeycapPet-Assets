# EVO75S 阳极星空灰原配

本套对应 [TickType 京东商品 100463860496](https://item.jd.com/100463860496.html) 的 80 键装机图。主要依据是 [3000 像素主图](https://img30.360buyimg.com/imgzone/jfs/t1/600808/15/2642/724646/6b18ccdeF7e523f70/0083bb8bb8cecfcf.jpg)，另有 [1500 像素参考图](https://img10.360buyimg.com/imgzone/jfs/t1/601259/7/5091/127358/6b1bae40F9d215b76/00835dc5dc485334.png)。两张图归档于 originals。视角和照明趋同，无法据此分离光照与材料本色。

按键位置、键宽、行号和帽形按 EVO75-Basalt 接口复用，间距 19.05 mm。13 种 CAD 几何用于外观拟合，生产规格与注塑曲面未获独立测量。56 颗白键、17 颗灰键及 7 颗彩键分别指定底色。彩键为橙色 1 与上、黄色 2 与左、蓝色 3 与右、绿色下。功能键按主图绘制双层图标，灰键的白色文字包括 Win。空格留白。字母和图标按矫正后的图像手绘，Esc 与回车的标志近似描摹，导航键、小字和部分标点采用 Arial 轮廓。材质采用哑光聚合物近似，粗糙度、微纹理和颜色用于棚拍下的视觉匹配。

## 重建

从项目根目录运行。需 Windows GDI+、Python 的 NumPy 和 Pillow、Node、three 0.174.0、resvg。生成的 79 张透明底 SVG 已转轮廓，打开 GLB 无需安装字体。只有生成检查图的 audit.cjs 额外使用 @napi-rs/canvas。若依赖已装在常规项目目录，可以省略 NODE_PATH 设置。

```powershell
$k = "outputs/KeycapPet"
$s = "$k/library/keycaps/EVO75S-StarGrey"
$env:NODE_PATH = (Resolve-Path "work/qk60he/deps/node_modules").Path + ";" + "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules"
python -B "$s/build_kit.py"
python -B "$k/tools/keycaps/build.py" "$s/kit.json" --out "$s/3d/model" --paint "$s/3d/finish.json" --resvg "$k/vendor/resvg/resvg.exe"
python -B "$k/tools/keycaps/verify.py" "$s/3d/model/evo75s-stargrey.glb" --resvg "$k/vendor/resvg/resvg.exe" | Tee-Object -FilePath "$s/3d/review/verified.json"
node "$s/audit.cjs"
```

模型位于 [3d/model/evo75s-stargrey.glb](3d/model/evo75s-stargrey.glb)。[校验记录](3d/review/verified.json) 由 verify.py 生成。[印花平铺检查图](3d/review/prints.png) 由 audit.cjs 从 GLB 各节点实际绑定的纹理读取，便于检查字形、方向和相对位置。图中没有添加渲染光源。
