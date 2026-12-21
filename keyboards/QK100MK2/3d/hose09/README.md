# QK100 Mk2 亮银 × 怪物橡皮管

[装配表](fit.json)分别保存印花、原始行和装机行。[来源校验](sources.json)包含两张用户原图和几何摘要。原配亮银、超新星、天际线沿用同一套面板与轴心。

校验时固定使用中性亮银外壳和同组摄影棚。第一次打样发现浅色空格上的硬边和两端偏暗，在新版[灯光](../perspective/STUDIO-V4.md)下复查，主刻略向键面内侧移动以保留边距。打字、前斜、左前斜均为透视。正俯视用正交相机。左前斜沿用 Kick75 的 −31.78° 方位、49° 俯角和 20° 横滚。网页提供动态显示与按压，整机 GLB 为静态交换场景，导入软件的环境光可能不同。

在 KeycapPet 根目录设置好现有的 NODE_PATH、KEYCAPPET_BROWSER 和 Python，先完成[键帽库](../../../../keycaps/Monster-Rubber-Hose/README.md)导出。以下示例在独立输出目录生成可旋转试敲版、整机和多角度实渲图。

~~~powershell
$t = 'library/keyboards/QK100MK2/3d/hose09'
$d = 'artifacts/RubberHose'
New-Item -ItemType Directory -Path $d -Force | Out-Null
python -B "$t/fit.py"
node "$t/build.cjs" "$d/QK100.html"
node "$t/render.cjs" "$d/QK100.html"
node "$t/exercise.cjs" "$d/QK100.html" $d
node "$t/export.cjs" "$d/QK100.html" "$d/QK100-Silver-RubberHose.glb"
~~~

桌宠再烘焙使用 [perspective 说明](../perspective/README.md) 的暂存方式。将上述页面另存到暂存目录的 Hose.html，给 bake.cjs 和 rgb/led.py 传入 silver-hose。保持原机布局不变。校验时逐项比对五个机位的壳体、按键遮挡、LED 投影和点阵。
