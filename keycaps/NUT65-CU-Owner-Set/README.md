# NUT65 CU · U’re 夏日

[独立模型 · 67 颗](3d/model/nut65-cu-owner-set.glb) · [装机选键清单](assembly-source.json) · [逐键印花](2d/art/) · [来源与拟合范围](originals/SOURCES.md)

这份模型保留 NUT65 CU 上实际使用的 67 颗，包含 BASE-1 的 63 颗和 NOVELTIES-2 的 4 颗。沿用素材编号 `NUT65-CU-Owner-Set` 与装配目录 `owner-cherry`。键帽图案按《夏日》套件选取，开关矩阵、键宽、轴位和输入键码保持不变。

| 键位 | 套件行 / Cherry 剖面 | 分区 | 印花 |
| --- | --- | --- | --- |
| Insert | R4 / R1 | NOVELTIES-2 | 红底飞翼信封 |
| Delete | R3 / R2 | BASE-1 | 浅蓝底 Delete |
| PageUp | R2 / R3 | NOVELTIES-2 | 冰淇淋杯 |
| PageDown | R1 / R4 | NOVELTIES-2 | 红底棒棒糖 |
| 右 Shift | R1 / R4 | NOVELTIES-2 | 1.75u 的 Hello, summer |
| 上、左、下、右 | R1 / R4 | BASE-1 | 纸飞机、四颗心的气泡、红星、爱心 |

F、J 保留定位条。6.25u 凸面空格的白蓝分界在宽度的 46.2% 处，延续至帽裙。独立 GLB 的每颗键帽均有以键码命名的父节点，局部单位为毫米，根节点以 0.001 的比例转换为米。UV0 放置键面印花及底色，UV1 承载微法线和粗糙度，沿用[原配材质生成器](../stock_finish.md)中的 `nut` 配方。

## 重建

在 KeycapPet 项目根目录运行。GLB 导出依赖与浏览器路径见[原配导出说明](../stock_finish.md)。脚本使用本地的轮廓和图案，不读取照片或系统字体。

```powershell
$caps = 'library/keycaps/NUT65-CU-Owner-Set'
$board = 'library/keyboards/NUT65-CU/2d'
python -B "$caps/2d/build_motifs.py"
python -B "$caps/3d/model/artwork.py"
node library/keycaps/stock_finish.cjs NUT65-CU-Owner-Set
python -B "$board/source/build_vectors.py" --assets work/summer-2d
Get-ChildItem work/summer-2d -Filter 'atlas*.svg' | ForEach-Object {
    & vendor/resvg/resvg.exe --skip-system-fonts $_.FullName (Join-Path $_.DirectoryName ($_.BaseName + '.png'))
}
```

[插画](2d/build_motifs.py)和[字形轮廓](2d/legends.json)由两个导出器共用。[三维图集脚本](3d/model/artwork.py)同时写出逐键透明 SVG 和选键清单。二维重建结果中，将六组 SVG、PNG 图集与 `keyboard.svg`、`layout.json` 放进[二维装配](../../keyboards/NUT65-CU/2d/runtime/owner-cherry/)。底壳、相机和[三维成品](../../keyboards/NUT65-CU/3d/builds/owner-cherry/baked/)归入[键盘装配](../../keyboards/NUT65-CU/assemblies.json)。
