# Evo75 阳极紫原配键帽

[三维 GLB](3d/model/evo75-tyrian.glb) · [清单](kit.json) · [完整配列预览](3d/review/evo75-tyrian-all.png) · [复核记录](3d/review/check.json)

该模型为 Evoworks / Ticktype Evo75 Anodized Tyrian 的整机原配键帽，含 80 颗可独立取出的键帽、13 种 CAD 帽形及 79 份逐键矢量字形。素面空格键保留凸面。右下星芒结构单独属于机身灯效控制组件。

## 证据和范围

- [Ticktype 顶视图](https://www.ticktype.com/cdn/shop/files/1e48736ccf1a588ee9d8adb87df73575.png?v=1780564721&width=1946) 对应[共享原图 s08](../../keyboards/EVO75/originals/official/s08.png)。基于 1946 × 1946 原始像素，单独拟合各排键帽顶面、印花轮廓与键位。印花是带子路径与内孔的 SVG，查看器不依赖字体，不使用整张产品截图贴花。
- [Qwertykeys 阳极紫斜视图](https://www.qwertykeys.com/cdn/shop/files/e552f2b5d7c22f2b2df3fae588eccf0c.png?v=1792577783&width=5120) 对应[共享原图 04](../../keyboards/EVO75/originals/official/04.png)。交叉核对左右 Shift、右侧导航、底行三个方向键的间隔、玫紫 Esc 和回车配色。
- [官方产品说明](https://www.qwertykeys.com/products/evo75) 记载 1.7 mm 五面热升华 PBT。采用库内 Cherry CAD 实体的曲面、裙部及轴座作为外观基准。未取得原厂模具，不能据此验证内壁厚度、轴座公差和精确印字工艺。粗糙度与底色按参考照片拟合，浅紫与淡紫白保留原图中的轻微色阶，色差可能部分来自原图布光。
- [逐键记录](2d/registration.json) 保存顶视图采样框、油墨边界和校验值。以绿色通道对比度检测抗锯齿过渡，在亚像素边界取点并重建二次曲线。Delete 字样内缩约 4% 防止压到圆角，小字的转折受原图像素限制。

## 配列与运动坐标

项目内 X 向右、Y 向上、Z 向打字者，GLB 长度单位为米。清单以 Esc 单元格的左上角为原点，单元格 U 宽度 19.05 mm。每键轴心按单元格尺寸的一半计算。装入机身时只加一次边框偏移，俯角由整机控制。

| 物理行 line | 键数 | 高度组 row | CAD 剖面 | 纵向起点 U |
| --- | ---: | ---: | --- | ---: |
| Esc | 14 | 4 | R1 | 0 |
| 数字 | 15 | 4 | R1 | 4/3 |
| Q | 15 | 3 | R2 | 7/3 |
| A | 14 | 2 | R3 | 10/3 |
| Z | 13 | 1 | R4 | 13/3 |
| 空格 | 9 | 1 | R4 | 16/3 |

F1、F5、F9 的左边界分别在 1.75、6.00、10.25 U。右 Shift 为 1.75 U，右侧为上箭头。底行 Fn 宽 1.25 U，至左箭头留 0.5 U 分隔。F、J 带定位条。所有键均使用实际 KeyboardEvent.code 或独立的 Fn 标识。

## 复核与重建

GLB 已检查尺寸、曲面排高、键间穿插、印花方向、材质和嵌入图像。使用 s08 裙部投影在 15 处复核回读轴心，误差最大 1.484 像素。这是同一参考内部配准偏差，不代表实物加工误差。[第一光位](3d/review/evo75-tyrian-detail.png)和[第二光位](3d/review/evo75-tyrian-detail-rake.png)在固定构图下检查反光和印花。

在 KeycapPet 工程根目录准备好 Python、Pillow、NumPy、Node.js、Three.js、Playwright、esbuild 和 resvg 后，可按以下命令复拍。

```powershell
$kit = "library/keycaps/EVO75-Tyrian"
$model = "$kit/3d/model/evo75-tyrian.glb"
python -B "$kit/build_kit.py"
python -B tools/keycaps/build.py "$kit/kit.json" --out "$kit/3d/model" --paint "$kit/3d/finish.json"
python -B tools/keycaps/verify.py $model --resvg vendor/resvg/resvg.exe
python -B tools/keycaps/preview.py $model --output "$kit/3d/review/view.html"
node tools/keycaps/review.cjs "$kit/3d/review/view.html" "$kit/3d/review"
python -B "$kit/audit.py" --resvg vendor/resvg/resvg.exe --viewer-check "$kit/3d/review/evo75-tyrian-light-response.json"
```
