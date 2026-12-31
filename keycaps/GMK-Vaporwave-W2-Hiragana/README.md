# GMK Vaporwave W2 · Hiragana 蒸汽波日文版

![GMK Vaporwave W2 · Hiragana 蒸汽波日文版 · 独立键帽全览](3d/preview/overview.png)

[独立模型 · 113 颗](3d/model/gmk-vaporwave-w2-hiragana.glb) · [逐键清单](kit.json) · [逐键印花](2d/art/) · [装配映射](assembly-map.json) · [材质配方](3d/finish.json) · [来源与许可](originals/README.md)

淡紫字母区配玫红主刻与平假名副刻。数字行、E、Z 等键保留右上小字。Esc 和两颗回车均为深紫底。独立数字区顶行从左到右为「蒸、気、波、海豚」。

## 取键

- `base` 为 DYAD 湖青与雾蓝的 84 颗主键盘用键，采用 ANSI 横回车、WKL 底行和 7 U 凸面空格 `Space`。
- `pad` 为独立数字区的 21 颗键。顶行从左到右为 `Extra1` 至 `Extra4`，下方为 17 颗数字区常用键。加号和回车使用各自的竖向 2 U 剖面。
- `compat` 增收 Neo80 V2 RAW 紫的 8 颗底行键，含 7 颗 1.25 U 修饰键和 6.25 U 凸面空格 `Space625`。与 DYAD 共用的 79 颗按同一 ID 取用。
- Neo80 V2 上，海豚 `Extra4` 装在 Esc 键位。「蒸、気、波」对应的 `Extra1`、`Extra2`、`Extra3` 分别装在 Print Screen、Scroll Lock、Pause 键位。DYAD 的这四颗个性键全部位于数字区。
- [装配映射](assembly-map.json)按键盘和输入键码查找键帽 ID。GLB 节点名与清单 `id` 一致。[预览布局](presentation.json)保留装机时的键位。只收录定稿中实际使用的键帽，市售套件未逐颗清点。

## 尺寸与印花

清单 `x`、`y` 以展示配列左上角为原点，向右、向前增加。`w` 和 `h` 以 U 计，键距 19.05 mm。GLB 使用米，+Y 向上，+Z 朝向使用者。数字区与主键盘的间隔仅用于展示。

功能行和数字行的 `row` 为 4，Q、A、Z 行依次为 3、2、1，底行为 1。Cherry 剖面从 R1 到 R4，具体网格见 `sourceModel`。F、J 与数字区 5 带定位条。

111 张透明底 SVG 可以逐颗编辑，空格无字。`art` 从 `2d/` 解析，`color` 对应 `palette` 中的帽体色，`ink` 记录字符色。预览由独立 GLB 导入 Blender 后渲染。
