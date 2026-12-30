# QK60 HE 超淡粉原配键帽

机主装机的 61 颗键帽分五行排列，各行分别为 14、14、13、12、8 颗，每行 15u。白色字母偏左上，数字和标点采用上下双层字符。W、A、S、D 的印花下沿有青色短线。Esc、Fn 为薄荷色，Enter 略偏珊瑚粉。6.25u 凸空格左端有三道粉色斜纹。右下依次为 Alt、Menu、Ctrl、Fn，各 1.25u。[逐键清单](kit.json) · [逐键矢量印花](2d/art/) · [照片依据](originals/SOURCES.md)

三维模型使用仓内 Cherry CAD，数字、Q、A、Shift 和底排行分别对应用于拟合的 R1、R2、R3、R4、R4 剖面。1u 采用 19.05 mm 键距，实物未拆帽测量，边缘圆角、细小定位条和顶面曲率按照片及 CAD 拟合。按实拍单独绘制 A–Z 的圆头笔画、Tab、Shift、Enter、Backspace 的箭头、部分标点和空格斜纹。数字、其余符号和文字采用调整过长宽比的 Bitstream Vera 轮廓。[CAD 与行高](../../../docs/keycap-restoration.md) · [字体许可](../Kick75-nSA/licenses/Bitstream-Vera.txt)

[独立 GLB](3d/model/qk60he-frost.glb) 和桌宠的 61 颗键帽共用 13 种完整的中空几何，包括内裙、下缘、加强筋和轴座。微表面法线和粗糙度使用相同的毫米尺度。顶面能模糊透出下方方框和十字轴芯，侧裙有更长的有效光程，白色印字单独遮光。Enter、Esc、Fn 与浅粉长键按各自的染色深浅控制透射。在装配模型中，帽体和轴芯随按压一起移动，固定轴盖留在定位板上。[整机装配](../../keyboards/QK60HE/3d/builds/stock-frost/) · [材质参数](3d/model/frosted-pc.json)

## 装机对照

右侧磨砂微距中，括号键、回车、右 Shift 的无字区高频亮度残差分别约为 7.8、4.9、6.9 灰阶，详见[取样方法](originals/SOURCES.md)。微粒按细砂和较宽的凹坑两层生成，染色键的法线强度低于透色键，磨砂粗糙度按颜色单独拟合。保持原有印字遮光、1.15 mm 冠面与 2.7 mm 裙壁光程。在 Blender 4.5.9 的双灯位局部试渲中，以临时白色十字作透射参照，检查括号顶面透出的轮廓和珊瑚粉回车的散射。独立模型只含帽体。

以俯视实拍（本地参考）中退格键的冠面宽度为参照，箭头从旧版的约 14% 加长至约 25%。左 Shift 箭头高度约占可印高度的四成。用左上角（本地参考）复核 Tab 和 Esc 左缘留白，用右侧微距（本地参考）复核分号的圆点、回车箭头的折角和透过方括号键看到的轴芯。

整机的 [Three.js 材质](3d/model/caps.js)按局部视线估算穿过轴座圆筒的光程。靠近键面的十字轴芯和防尘框较清晰，定位板方向散射较宽。圆筒直径 5.50 mm 取自复用的 CAD。散射和衰减依照片拟合，独立 GLB 使用标准透射和体积材质，实际效果随查看器变化。

## 重建和校验

在仓库根目录运行以下命令。导出工具使用与场景相同的 Three.js、仓内 resvg 及 Python 的 NumPy、Pillow。

```powershell
python library/keycaps/QK60HE-Frost/build_kit.py
python library/keycaps/QK60HE-Frost/3d/model/mould.py
python tools/keycaps/build.py library/keycaps/QK60HE-Frost/kit.json --out library/keycaps/QK60HE-Frost/3d/model --paint library/keycaps/QK60HE-Frost/3d/model/frosted-pc.json
python tools/keycaps/verify.py library/keycaps/QK60HE-Frost/3d/model/qk60he-frost.glb --resvg vendor/resvg/resvg.exe
python tools/keycaps/preview.py library/keycaps/QK60HE-Frost/3d/model/qk60he-frost.glb --output build/keycaps/QK60HE-Frost-Keycaps.html
```

模型校验逐像素比较全部 61 份印花及其透射遮罩，并核对行剖面、键位、尺寸、UV 方向、顶面和裙壁的有效光程及相邻帽体是否相交。离线查看器可放大单颗和转动灯位。
