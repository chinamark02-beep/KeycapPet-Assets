# QK100 Mk2 草莓粉 × 安可拉的灯

[原配与试搭](../../../../../../QK100Mk2-Ancore-Compare.png) · [细节](../../../../../../QK100Mk2-Ancore-Details.png) · [打字机位](../../../../../../QK100Mk2-Ancore-Light.png) · [离线试敲](../../../../../../QK100Mk2-Ancore-Light.html)

配色与印花来自库里的 [MONSTER LAB 安可拉的灯](../../../../keycaps/Ancore-Light/README.md)。全套 174 颗中取出 100 个不同的组件，逐一核对行号、宽高与位置。保留 [03 版](../edition3/NOTES.md) 的键帽外壳、套筒、轴体及键程。图案与漆层参数取自同一套件 GLB，浅贝粉 62 颗、酒红 21 颗、蓝灰 6 颗、橄榄灰 11 颗。光源与清漆高光按预览中的环境照明拟合。

| 实际键位 | 使用的库件 | 说明 |
| --- | --- | --- |
| Home、退格、回车、左 Alt | NovelAngle、NovelDoubleHorn、NovelReturn、NovelElbow1p25A | 套件展示搭配里适配本机的主题键 |
| Fn | NovelDoor | 原 Fn 为 1.25u，机身为 1u。门廊图案替代印字，保留 Fn 物理键码 |
| End、Delete、Page Up、Page Down | EndR4、DeleteR4、PgUpR3、PgDnR2 | 对应本机的分行兼容键 |
| 空格 | Space | 6.25u 酒红长空格 |

[装配映射](map.json)记录每颗键的印花和漆层。pack.cjs 读取套件 GLB 内嵌的 PNG 及金属漆通道，压缩进 textures.json。keys.js 将其映射到 03 版键帽，保留足够的无字边缘与侧壁。该预览衡量不同键帽的搭配观感，不能反映实物色差与量产装配公差。

从本工作区根目录加载工作环境后可重建下列文件。对照图使用两份实际交互页面分别渲染。验证脚本比较五个视角的投影、100 个库件和七组按压回弹，结果保存在输出目录的 verification.json。

```powershell
. ./work/qk-finishing/environment.ps1
$e='outputs/KeycapPet/library/keyboards/QK100MK2/3d/trylight'
$r='work/qk100/trylight/reproduction'
node "$e/pack.cjs"
node "$e/build.cjs"
node "$e/proof.cjs" "$r" both
node "$e/sheet.cjs" "$r"
```