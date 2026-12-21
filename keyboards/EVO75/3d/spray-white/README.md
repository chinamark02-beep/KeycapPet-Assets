# EVO75 ｜ 六组试装与原配对照

六种试装使用相同的初代 EVO75 外壳几何、80 个键位和一组灯光。文件名末尾的 Stock 是喷涂白原配对照。成品用 Blender 4.5.9 的 Cycles 渲染，标准图宽 2560 像素。左前斜视沿用 Kick75 的方位角 −31.78°、仰角 49° 和滚转 20°。

| 文件代号 | 套件与键帽 | 选键 |
| --- | --- | --- |
| Nova-Skyline | 喷涂白 × 土酱天际线 | 白色短右 Shift、CHKL / CDU / INFO / COMM 导航列 |
| Nova-Calkis | 喷涂白 × 可尔必思 | 红色 Esc、Enter，蓝色方向区 |
| Nova-Yakeylt | 喷涂白 × 土酱乳酸菌 | 数字排 14 颗加 Home 红色封盖，Yakeylt 横回车 |
| Baby-Yakeylt | 喷涂粉 × 土酱乳酸菌 | 与喷涂白使用完全相同的 80 颗键帽 |
| Eclipse-Hose | 喷涂灰 × 橡皮管 | 蓝色手势 Esc、杏色 Shift、蓝色回车 |
| Gold-Supernova | 阳极砂金 × 怪物超新星 | Base 01 搭配 48 颗 Color 03 增补 |
| Nova-Stock | 喷涂白 × 原配 | 灰白红字，红色 Delete 和 Enter |

## 如何看图

- Six.png 与 Typing.png 分别是左前和打字位总览。Nova.png 包括白色套件的原配对照，Yakeylt.png 可直接比较粉白两种外壳。
- Compare.html 是离线分屏对照，可任选两组试装，在五个角度切换。使用高清渲染压缩副本，原始 PNG 在 images 目录。
- Preview.html 是独立实时三维预览，使用鼠标拖动转向、滚轮缩放、点击或按键试敲。实时环境反射和细纹与 Cycles 有差异。
- blend 目录保存七个独立的 Blender 工程，包含打包纹理、灯光及九个相机。第 1 帧为左前斜视，时间轴上的标记用于切换机位。models 目录下的 GLB 含装配模型和基础材质，可在其他三维软件中自行布光。

## 适配边界

按 [Qwertykeys 初代 EVO75 产品页](https://www.qwertykeys.com/products/evo75) 和同色正反图拟合喷涂白、粉、灰。喷涂壳分别设置粉末细纹和漫反射，阳极砂金保留既有金属和磨边。材料参数没有经过实体色卡或光泽仪测量。近景明暗和反射受灯位影响。格栅、铭牌、控制键金属环和拨杆按对应版本分色。

超新星和橡皮管的 Delete、PgUp、PgDn 沿用原印花，分别按同套 F1、Q、A 的行高曲面适配。实物上使用原键时存在排高差异。乳酸菌的 1.25 U Fn 选用 125ml 增补。天际线的 PgDn 使用同排高的 COMM 键帽。印花更替不影响键位功能。所有模型供外观试装，未检验实际制造公差。

## 本地复拍

沿用 3d/model 中的 STEP 几何与先前验证的装配。初代喷涂白、粉、灰正反原图见 ../../originals/spray-white，阳极砂金见 ../../originals/anodized/gold.png。白壳图在 2048 像素宽时以 (630,180)、(1270,760)、(919,1640) 观察同光源下喷涂颜色的相对关系，右下银框按钮和背面接口留作复核。第一轮盖板偏亮、银配重偏紫，第二轮降低饰件亮度、换为中性镜银底色，并调整侧向灯光，复查两种角度。记录在 work/evo-white 下。每一个色号只对应同一套材料，未在图片上补绘。

在项目根目录运行 caps/fit.py 与 caps/audit.py，依赖 NumPy 及现有清单。随后使用 Node 运行 assemble.cjs 和 combinations.cjs，需项目 sharp、resvg 和 BlueStudio、Anodized 的整机基线。catalog.json 列出交付模型。各取键表在同名 JSON 中。

以 Blender 后台运行 studio.py，双横线后的参数依次为 GLB、输出目录、模型文件主名、2560、32、机位列表、blue-studio、save。通用机位列表为 left,typing,front,top,detail。配重和接口复查另加 rear、bottom。Blender 使用 src/three/series/studio.py 与 blue/optics.py 的同一摄影棚。

运行 view.cjs、view-test.cjs、gallery.cjs 和 sheets.cjs 生成预览与图册，再用 Blender 后台执行 src/three/series/reopen.py，参数为输出目录与 catalog.json。最后运行 verify.py 回读交付 GLB、顶点数据、印花、相机和预览中的内嵌文件。桌宠装配与已安装程序保持不变。
