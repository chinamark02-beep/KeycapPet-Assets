# B 与 C 的同机位投影

[网格对照数据](mesh-comparison.json)与[相机](cameras.json)记录了同一批照片的标点和角度。将实际装配的可见几何投影到 1000 × 750 的整幅照片。数值为各组二维点到标点的均方根距离，单位为像素。

| 部位 | 观测数 | B | C | 误差变大的观测数 |
| --- | ---: | ---: | ---: | ---: |
| 长槽外口两端弧心 | 4 | 2.163 | 1.677 | 1 |
| 两端短孔直边切点 | 10 | 2.646 | 2.120 | 4 |
| 左右前梁折点 | 6 | 2.208 | 0.896 | 1 |
| 前端两颗螺钉 | 4 | 3.617 | 3.617 | 0 |
| 铭牌左端边界 | 6 | 2.686 | 2.686 | 0 |

长槽、短孔和折点参与过拟合。各组误差变大的最大值依次为 0.49、1.33 和 0.25 px。两颗螺钉中心及铭牌左端外边界沿用 B，C 版修改了铭牌凹槽的内部轮廓。详细结果见数据中的 C_minus_B。前角相对位置仍以右前斜拍作补充检查，不应将像素误差解释为零件公差。

工作区根目录可复测如下。

```powershell
. ./work/qk-finishing/environment.ps1
$p='outputs/KeycapPet/library/keyboards/QK60HE/3d/contour'
node "$p/survey/extract.cjs" work/qk-hybrid/b.html work/qk-c/b-mesh.json
node "$p/survey/extract.cjs" work/qk-c/c.html work/qk-c/mesh.json
& $qkPython -B "$p/survey/project_mesh.py" work/qk-c/b-mesh.json work/qk-c/mesh.json --output "$p/survey/mesh-comparison.json"
```