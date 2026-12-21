# 土酱乳酸菌 · Yakeylt

依据用户提供的 [配列图](originals/Yakeylt.png) 和 [近照](originals/Details.png) 复刻。全套 [GLB](3d/model/tut-yakeylt.glb) 包含 201 颗独立键帽，分为基础 87、数字区 17、兼容 43、分裂空格 2、主题增补 52。197 颗有独立 SVG 印花，4 颗白板，使用 25 种几何。图案、行高与宽度记录在 [清单](kit.json) 中。

[红排取键表](qk100-yakeylt.json) 使用 19 颗红底键。主键区从反引号到 Backspace，Delete 位为封盖，数字区为 Num、÷、×、−。主回车采用 2.25 U 横向 Yakeylt 字标。Page Up 和 Page Down 为两颗笑脸，Print Screen 为小瓶，Fn 为 100ml。功能按键映射保留。另有 [奶油原配](qk100-map.json)。

## 材质和外形

按 PBT 制作，采用无清漆、微颗粒和非金属漫反射。热升华为渲染预设，工艺未经实物确认。配色依照片拟合，未做实体色样测量。使用已有 Cherry 分行曲面，印花按配列图复绘。分裂空格尺寸、营养表小字、图章和异形键细节为近似，内部尺寸不能用作开模依据。瓶身 ISO 回车的红条包到上缘和后壁，在独立配列中展示。

## 素材结构

- `2d/art/` 是可编辑字形和图案，`3d/finish.json` 及同级纹理描述表面。
- `build_kit.py` 在 KeycapPet 原目录下运行，读取 QK100 Mk2 键位生成印花、清单及选键表。字形导出使用 Windows GDI+。
- `presentation.json` 为键帽浏览器准备整套、QK100 和 ISO 局部配列。GLB 已内嵌贴图，可以直接导入三维软件。
