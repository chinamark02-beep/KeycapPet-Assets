# EVO75 初代 · Anodized Tyrian 材质试版

原配 80 键。基准模型位于 outputs/Anodized/models/EVO75-tyrian.glb。产物集中于 outputs/EVO75-Tyrian05，原版 GLB 和初步试片单独保留。

取样依据为 originals/sources.json 的 04 项。采用原厂正反图与现有 anodized/register.json 进行透视对齐。OEM 色值仅表示画面中间色。图像受光照、白平衡和视角影响，不能反推唯一的阳极染色配方。

coating.py 仅调整上框、下盖、右下控制件的外圈和内座。保留板件、纹理、键帽、按键行程及背部镜面配重。studio.py 调用共享 Cycles 棚，使用原有曝光和镜头，在金属上加入偏紫的掠射反射及细砂纹理。strips.py 控制前沿及内缘的反光条。对照图 Compare.png 采用同光同机位重新渲染的新旧模型。Reference.png 为官方图与近似同角度的渲染，保留各自的光照。Preview.html 是自包含的实时三维预览，最终色泽以 Cycles 出图为准。

## 复现

从工作区根目录执行，以下用 python、blender、node 指代项目运行时。沿用项目的 NODE_PATH 与 ESBUILD 设置。

```powershell
$t="outputs/KeycapPet/library/keyboards/EVO75/3d/tyrian05"
$d="outputs/EVO75-Tyrian05"
python -B "$t/coating.py" Tyrian
node "$t/reference.cjs"
blender -b --factory-startup --python-exit-code 2 -P "$t/studio.py" -- "$d/models/EVO75-Tyrian.glb" "$d" EVO75-Tyrian 2460 48 "left,typing,match,front,rear,detail,escape,top,bottom" cal strips
blender -b --factory-startup --python-exit-code 2 -P "outputs/KeycapPet/src/three/series/reopen.py" -- "$d" "$t/catalog.json"
blender -b --factory-startup --python-exit-code 2 -P "$t/studio.py" -- "$d/models/EVO75-Prior.glb" work/tyrian05/proof EVO75-Prior 1980 23 "match,left" strips wide-proof
blender -b --factory-startup --python-exit-code 2 -P "$t/studio.py" -- "$d/models/EVO75-Tyrian.glb" work/tyrian05/proof EVO75-Tyrian 1980 23 "match,left" cal strips wide-proof
node "$t/sheets.cjs"
node "$t/view.cjs"
node "$t/view-test.cjs"
python -B "$t/sample.py" OEM Tyrian
python -B "$t/audit.py"
```


## 定稿与换帽

用户确认阳极紫后，桌宠原配装配 evo75-tyrian 指向 Tyrian05 定稿。用 src/three/blue/native 的 author.cjs、finalize.py、verify.cjs 和 nativecheck.py 分别指定 evo75-tyrian，设置 KP_NATIVE_OUT 为 work/tyrian05/approved。执行本目录的 register.py 只更新 stock-tyrian，重新校验打包目录。变更前后文件摘要保存在 native-validation.json。桌宠采用 Three.js 分层图，前梁使用单独的反光板，原生程序截图在输出目录 App 下。原来的安装包仍为历史版本。

独立试装使用 caps/capfit.py，校验后将 work/tyrian05/caps 中的 taro、polatute、hose 三份 GLB 依次复制为 TryOn/models 下的 EVO75-Taro.glb、EVO75-Polatute.glb 和 EVO75-Hose.glb。每组均以 studio.py 渲染，输出目录为 TryOn，参数为装配名、2460、36、left,typing,detail,top,front,escape 和 cal strips tryon。使用 tryon.json 回读工程。用 tryon-sheets.cjs 生成对比，再给 view.cjs 和 view-test.cjs 传 --try-on 生成及测试离线交互页。

芋泥啵啵使用 Alpha-A 与 Mod，复古白紫导航键使用 Sun、Exposure、Focus 的对应排高，橡皮管用蓝色拳头 Esc。橡皮管的 Delete、PgUp 和 PgDn 印花转至同套相应行的 1U 键帽曲面，实物需核对行高。三套均保留原功能、1.75U 右 Shift 和 6.25U 空格。检查结果见 TryOn/check/QA.json。
