# KeycapPet 素材库

## 桌宠换装

请从 [KeycapPet 公开版](https://github.com/chinamark02-beep/KeycapPet-Public/releases/latest) 安装 1.16.2 或更新版本。在托盘菜单打开 **素材库 → 公共素材**，选中需要的键盘，点击 **下载并安装**，再点击 **应用到桌面**。公共素材无需 GitHub 登录。

手动下载请打开 [运行时素材](https://github.com/chinamark02-beep/KeycapPet-Assets/releases/tag/keycappet)，为每套搭配选择对应 ZIP 并直接导入桌宠。仓库源码包与重建实验包用于建模研究，不能作为键盘包导入。

参考图、品牌、键帽图样和第三方模型的权利归各自权利人。请查阅对应目录的来源和许可说明。程序的 GPL 许可只适用于程序代码，使用第三方素材前请核实相应授权。

### Neo 与 DYAD 桌宠

在搭配库刷新后搜索 Neo，可查看以下两套透明背景桌宠。每套均有俯视、打字、前斜、左前斜和后斜视图。

- [Neo108 · RAW 阳极银 × FBB 几何 GEOMET 200](keyboards/Neo108/) · [下载 108 键桌宠](https://github.com/chinamark02-beep/KeycapPet-Assets/releases/download/keycappet/neo108-raw-silver-geometry.zip)
- [Neo80 V2 · RAW 阳极紫 × JTK 幻境](keyboards/Neo80V2/) · [下载 87 键桌宠](https://github.com/chinamark02-beep/KeycapPet-Assets/releases/download/keycappet/neo80v2-raw-purple-illusion.zip)

[DYAD 80 Cyan × GMK Vaporwave](keyboards/DYAD80/) 提供透明背景、五机位和七档按键行程。[浏览 18 套独立键帽](keycaps/DYAD-Neo.md)，包括装机选键、兼容键、印花和材质。

### 键帽材质 · 第二版

[材质核验索引](keycaps/material-audit.json)记录 53 个键帽目录下 58 份独立 GLB 的文件指纹和实际引用的表面贴图。13 套原配的取键和重建方式见[原配材质](keycaps/stock_finish.md)。从键帽目录的 `3d/model/` 选择新版源资产。旧装配、以前的验收记录、桌宠按压帧和安装包保留原状。

常规 18 套按各自 `3d/finish.json` 分配微法线和粗糙度。热升华参考[橡皮管装机](keycaps/Monster-Rubber-Hose/originals/)与[乳酸菌局部](keycaps/TUT-Yakeylt/originals/)。只有配列图的套装采用同类外观拟合。金属漆、磨砂 PC 和 [HX20 灯窗](keycaps/GLOVE-HX20/)沿用独立光学分区。红警备用主题键 NovelAlien、NovelBinGrey、NovelBinRed、NovelCherryEnter 的旧版内嵌字图与当前 SVG 光栅化结果有差异，材质更新保留原 GLB 图案。

[键盘](keyboards/)按套件型号归档，[键帽](keycaps/)按套装名称归档。原始文件、可复用模型与桌宠实际读取的文件各有确定的位置。打开键盘目录中的 `assemblies.json` 可以看到已完成的键盘与键帽搭配及其显示能力。

| 素材 | 原始素材 · `originals/` | 二维素材 · `2d/` | 三维素材 · `3d/` |
| --- | --- | --- | --- |
| 键盘 | 机主照片、实际使用的厂商图或尺寸图、来源索引；有录像或工程文件时另分目录 | `source/` 保存配列与生成器，`runtime/<组合>/` 保存该装配在 App 中使用的最终二维布局和图集 | `model/` 为键盘模型与布光；`builds/<组合>/baked/<机位>/` 为 App 使用的壳体底图、逐键行程图集、遮挡次序及已实现的灯光数据 |
| 键帽 | 套件总表、装机图、特殊键近照及原始剖面依据；共享照片在来源索引里链接 | 可编辑的逐键印花、图形或字形轮廓，已制作的安可拉印花在 `2d/art/` | `model/` 为可复用的模型；两套安可拉的 GLB 均能在 Blender 单独取出任一颗键帽 |

### 独立试装

[Matrix SOLO 60 · 阳极红 × 安可拉的灯](keyboards/Matrix-SOLO-60/) 按标有 SOLO63 的定位板装配，含九视角成片、Blender 工程和 GLB。仅供外观预览，未加入桌宠安装包。

### 当前资产

| 键盘 | 已完成的桌宠装配 | 键帽资料 |
| --- | --- | --- |
| [Matrix PLATO · 花](keyboards/Matrix-Plato-S2/MEASUREMENTS.md) | [葵花黄和海蓝](keyboards/Matrix-Plato-S2/assemblies.json) · WKL 84 键、五个三维机位、整键琥珀，打字和左前斜视支持猫爪 | [怪物橡皮管](keycaps/Monster-Rubber-Hose/) |
| [EVO75](keyboards/EVO75/assemblies.json) | 六色原配、冰蓝四种换装、阳极灰 HX20 | 原配、土酱飞鸟、可尔必思、土酱硬地、土酱天际线、[GLOVE HX20 ALPHA-LED](keyboards/EVO75/3d/hx20-led/) |
| [DP104](keyboards/DP104/assemblies.json) | 三色原配、波波蓝四种换装 | 原配、土酱飞鸟、可尔必思、土酱硬地、土酱天际线 |
| [EVO80](keyboards/EVO80/) | [owner-mix](keyboards/EVO80/3d/builds/owner-mix/) · 机主原有混搭，含镀金 Esc | [EVO80 机主混搭](keycaps/EVO80-Owner-Mix/) |
| [NuPhy Kick75](keyboards/Kick75/) | [nsa-stock](keyboards/Kick75/3d/builds/nsa-stock/) · 低轴版 | [Kick75 nSA](keycaps/Kick75-nSA/) |
| [NUT65 CU · 阳极红](keyboards/NUT65-CU/3d/g2/) | [owner-cherry](keyboards/NUT65-CU/3d/builds/owner-cherry/) · [ancore-light](keyboards/NUT65-CU/3d/builds/ancore-light/) | [U’re 夏日](keycaps/NUT65-CU-Owner-Set/) · [安可拉的灯](keycaps/Ancore-Light/) |
| [Neo108 · RAW 阳极银](keyboards/Neo108/) | [raw-silver-geometry](keyboards/Neo108/3d/builds/raw-silver-geometry/) | [FBB 几何 GEOMET 200](keycaps/FBB-Geometry/) |
| [Neo80 V2 · RAW 阳极紫](keyboards/Neo80V2/) | [raw-purple-illusion](keyboards/Neo80V2/3d/builds/raw-purple-illusion/) | [JTK 幻境](keycaps/JTK-Illusion/) |
| [DYAD 80 · Cyan](keyboards/DYAD80/) | [cyan-vaporwave](keyboards/DYAD80/3d/builds/cyan-vaporwave/) | [GMK Vaporwave W2 平假名](keycaps/GMK-Vaporwave-W2-Hiragana/) |
| [QK100 Mk2](keyboards/QK100MK2/3d/perspective/README.md) | [三种原配、草莓粉及亮银试搭](keyboards/QK100MK2/assemblies.json) · 100 键、五个三维机位、整键琥珀、幻彩、涟漪和按键点阵 | [草莓粉](keycaps/QK100MK2-Pink/) · [海蓝](keycaps/QK100MK2-Blue/) · [亮银](keycaps/QK100MK2-Silver/) · [安可拉的灯](keycaps/Ancore-Light/) · [怪物超新星](keycaps/Monster-Supernova/) · [土酱天际线](keycaps/TUT-Skyline/) · [怪物橡皮管](keycaps/Monster-Rubber-Hose/) |
| [QK60 HE 超淡粉](keyboards/QK60HE/MEASUREMENTS.md) | [stock-frost](keyboards/QK60HE/3d/builds/stock-frost/) · 61 键、五个三维机位、整键琥珀、常驻幻彩和按键涟漪 | [QK60 HE 原配磨砂 PC](keycaps/QK60HE-Frost/) |

可供新装配选用的独立键帽套装包括[安可拉的灯（174 颗）](keycaps/Ancore-Light/)和[安可拉之心（168 颗）](keycaps/Ancores-Heart/)。两套均有独立键帽模型和印花。QK100 Mk2 另提供安可拉的灯装配。

### FBB

[红警](keycaps/FBB-Red-Alert/) 145 颗、[法语](keycaps/FBB-French/) 147 颗、[几何](keycaps/FBB-Geometry/) 145 颗。每套保留完整键帽模型、配列图和逐键印花。几何的前侧印字位于独立的 `2d/front/`。三套均提供 [QK100 Mk2 亮银试装](keyboards/QK100MK2/3d/fbb10/) 和独立的桌宠模型包。当前内置装配清单保持原样。

### EVO75 · 喷涂配色与砂金试装

[六组试装和喷涂白原配](keyboards/EVO75/3d/spray-white/)包含天际线、乳酸菌红排、可尔必思红色点缀、橡皮管和超新星 Color 03。

### QK100 Mk2 草莓粉 · 土酱乳酸菌

[乳酸菌](keycaps/TUT-Yakeylt/)含 201 颗独立键帽、197 张印花和 275ml 瓶身 ISO 回车。[草莓粉试装](keyboards/QK100MK2/3d/yakeylt11/)保留 2.25 U 横回车，提供红色个性排及奶油原配。红排版另有独立桌宠包。

### 土酱 TUTKEYS

8 张配列图对应 6 套、1,047 颗独立三维节点和 1,016 张矢量印花。每套目录包含原图、清单、逐键图案及 GLB。外观依据配列图拟合，详细范围见各套说明。

| 名称 | 颗数 | 范围 |
| --- | ---: | --- |
| [土酱硬地](keycaps/TUT-Hardcourt/) | 177 | 含数字区、透色键、网球和计分牌 |
| [土酱对空六课](keycaps/TUT-Section6/) | 173 | 日文副刻、分行配色和主题赠键 |
| [土酱设计狗](keycaps/TUT-Designer/) | 158 | 基础套与 Num kit |
| [土酱管理员](keycaps/TUT-Admin/) | 171 | 主区、数字区、主题增补与 3 × 2 U 赠帽 |
| [土酱复古白紫](keycaps/TUT-Polatute/) | 153 | 相机主题增补及数字区 |
| [土酱芋泥啵啵](keycaps/TUT-Taro/) | 215 | Alpha-A 与 Alpha-B 各自搭配同一组 Mod |

[QK100 Mk2 海蓝、亮银试装说明](keyboards/QK100MK2/3d/hardcourt/README.md) · [套装验证记录](keycaps/TUTKEYS-verification.json)

### QK100 Mk2 亮银 · PBT 热升华试装

[怪物超新星](keycaps/Monster-Supernova/)含 Base 01 与 Color 03 共 181 颗，[土酱天际线](keycaps/TUT-Skyline/)共 152 颗。两套保留完整配列、独立 GLB 与 324 份矢量印花。[亮银试装](keyboards/QK100MK2/3d/pbt06/README.md)含两份 100 键装配模型和取键记录。上方土酱六套的历史清单及验证报告保持原状。

### 同一副外壳换键帽

EVO80 换上两套安可拉时，外壳模型和共用的 Cherry 几何继续复用。当前桌宠按固定机位合成图片，图集中已写入键帽的漆色、字样、反光及位置。制作两种搭配时，分别新增一个装配 ID，把各自获选机位导出到 `keyboards/EVO80/3d/builds/ancore-light/baked/` 和 `.../ancores-heart/baked/`。同一装配的琥珀、原色深压和半透明反馈共用该机位的行程图集，由宿主在按下和松开时合成，不必为每种反馈重做一整套动画。

### 新键盘从所需效果开始

先确定型号版本、搭配的键帽、显示模式、三维机位、按键触发和 RGB 灯效。将选择写入装配清单。只做「三维俯视＋整键琥珀＋无光」时，能力为 `modes=["3d"]`、`views=["top"]`、`effects=["color"]`、`lighting=["off"]`。只需提供物理按键布局及俯视的三份三维素材；布局可放在该组合的 `3d/builds/<组合>/layout.json`。打包器按清单收集文件，桌宠按可用能力提供菜单。[运行时模型格式](../KEYBOARDS.md) · [打包器](../tools/keyboard_assets.py)

| 制作任务 | 对应 skill |
| --- | --- |
| 键盘套件复刻、组合选择、材质与产品摄影布光 | [键盘复刻](../.agents/skills/keycappet-keyboard-replica/SKILL.md) |
| 套件总表清点、逐键纹样、原厂行高及漆面校准 | [键帽复刻](../.agents/skills/keycappet-keycap-replica/SKILL.md) |
| 从实拍复原灯色、运动方向、灯窗和遮挡 | [RGB 灯效设计](../.agents/skills/keycappet-rgb-lighting/SKILL.md) |
| 猫爪整臂素材、固定机位适配、按压同步与连敲回放 | [猫爪敲击动画](../.agents/skills/keycappet-typing-paws/SKILL.md) |
