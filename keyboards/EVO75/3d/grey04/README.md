# EVO75 阳极灰 × 土酱对空六课

模型沿用同一台 EVO75 的 CAD 外壳和 80 键装配。打字、前、左、背、俯视、底面、左点阵及右侧星芒八个固定机位沿用 finish02 的投影与相机矩阵，新增接口、字面两处细节静帧。主预览为 Section6，未改动桌宠菜单。

## 取色与复核

- 选择 [Anodized Basalt Grey](https://www.qwertykeys.com/products/evo75)。[官方正背斜图](https://www.qwertykeys.com/cdn/shop/files/eac0b2a83ade0d420eba51b9e147d93c.png?v=1792577731&width=5120) 约束壳色、原配键色、红色点阵、星芒按钮和铭牌、脚垫、镜灰配重。以 [同色后部照片](https://keyprokb.com/cdn/shop/files/evoworks-evo75-mechanical-keyboard-anodized-basalt-grey-side-profile.png?v=1756139833&width=2000) 复核切换拨杆、红色滑槽与 USB-C。保存的源图见 ../../originals/basalt。
- 原配 1 颗红色 Esc，56 颗中灰，23 颗炭黑。键帽库 EVO75-Basalt 从同为 ANSI 的阳极紫版复用相同的字形轮廓与行剖面，墨色、各键分组和材料从灰版核对。
- 对空六课来自 TUT-Section6 库内 173 键模型。从中选取骨白 29 颗、青绿 29 颗、石墨灰 22 颗。Delete、PageUp、PageDown、ShiftRight 使用 Delete4、PgUp3、PgDn2、AltShift2。主题版增加 Six、AgencyBar、Agency，分别对应 Escape、CapsLock、Enter。物理键码不变。
- 前梁上表面三块中间调的蓝红通道差由 19、16、20 改为 5、5、8。官方图选取接近明度的区域为 7、6、7。ga 调整金属基色与粗糙度，gb 提升前方反射并柔化明暗过渡。之前偏青且正面反射不足的问题已改善。review 目录保留试片、各版键位映射及校验数据。
- Blender 4.5 的 Cycles、AgX 高对比度、曝光 -1.93、96 采样。灯光关闭指机身灯效，棚拍面光和条形灯全程参与反射。颜色和表面参数依据图片估计，镜面图形使用表面纹理。装配验证只覆盖数字资产，不能证明实际加工公差或光学参数。

## 复拍

在此目录使用已配置 Three.js、Playwright、esbuild 和 @napi-rs/canvas 的 Node 环境。浏览器路径由 KEYCAPPET_BROWSER 传入。先按键帽库工具说明从 EVO75-Basalt/build_kit.py 生成清单、印花和 GLB。输出文件位于 outputs/EVO75-Basalt-04。

```powershell
node build.cjs
node proof.cjs stock glb section6 glb insignia glb section6 typing,1320,633 star,900,570 ui
blender -b --factory-startup --python-exit-code 1 --python studio.py -- Section6 final front typing left star guide legend rear bottom port top
blender -b --factory-startup --python-exit-code 1 --python studio.py -- Basalt final typing front
blender -b --factory-startup --python-exit-code 1 --python studio.py -- Insignia final typing front guide
node compare.cjs
python -B tone.py
python -B check.py
blender -b --factory-startup ../../../../../../EVO75-Basalt-04/EVO75-Section6.blend --python-exit-code 1 --python reopen.py
```
