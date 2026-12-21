# QK100 Mk2 导航列复核

旧版把 Delete 一列从主键网格中单独抽出，按一个固定横坐标定位。Backspace、反斜杠、Enter 和右 Shift 的右沿到相邻键的间隙均约 3.169 mm，A 和 S 之间只有 0.95 mm。

## 图像依据与坐标

- [亮银正面](../../originals/official/09.jpg)和[配列图](../../originals/official/34.png)表明这一列紧靠左边主键区。较宽的间隔在屏幕及数字区一侧。配列图只约束分组和中心线。
- [草莓粉官图](../../originals/official/12.jpg)逆时针转 90° 后，在第 585 行观察左沿。相邻 1U 节距约 172 px，Backspace 到 Delete 为 344 px，Delete 到 Num 为 392 px。后一段跨独立模块，拟合为 2.28U。取点和补充实拍记录见 [reference.json](reference.json)。
- [机身右边缘及控制区](../../originals/official/25.jpg)已用于配准。第一次按两侧外框对称分配偏差，9 个控制区中心相对图像的均方根误差从旧版 3.18 px 增至 15.57 px。第二次保留控制区和数字区的右侧定位，恢复到 3.18 px。这个数值只反映本图的配准结果。
- 以 19.05 mm 为 1U。主键区和 Esc 旁按键右移 1.435 mm，导航组左移 0.784 mm。相对位移 2.219 mm。键帽宽度、外壳包络、键程及投影方式保持原样。左右外框到主开口及数字开口的水平直边分别为 5.075 和 3.84 mm。这两处以及显示区间距仍属图像拟合。所有数值仅适用于可视化模型。
- [datums.py](../studio/datums.py)定义主键、导航、数字区基准。面板、按键中心、光学件及定位板共用基准或直接读取开孔。用 [check.py](check.py) 检查实体开孔和键帽下沿的平面距离，并以 [inspect.cjs](inspect.cjs) 读取原配、安可拉与五种土酱组合的实际网格。Fn 后的半键分隔保留。正俯视截图和打字透视图都用同一组机位复拍。

## 重建

按 [摄影棚说明](../perspective/README.md)配置依赖，另需 OpenCV 和 OCP。先备份上一轮 Studio.html 到暂存目录的 before/QK100Mk2-Studio.html，第一轮对称试算的记录已归档在 [centered-anchors.json](centered-anchors.json)。以 3d 目录作为工作目录，依次运行以下命令。$t 和 $out 为已建好的绝对路径。

```powershell
python -B studio/layout.py
python -B studio/export.py
python -B studio/travel.py
python -B studio/anchors.py
python -B runtime_layout.py $t
node perspective/build.cjs "$t/Studio.html"
node hardcourt/build.cjs "$t/Blue.html"
node hardcourt/build.cjs "$t/Silver.html" silver
node spacing04/inspect.cjs $t
node spacing04/sheet.cjs $t $out
```

按摄影棚说明烘焙四种装配和 RGB，使用上面生成的暂存布局。运行 `python -B spacing04/check.py $t` 后，用 [verify.py](../perspective/verify.py) 核验暂存包，原生验证目录取 `$t/verified`。再运行 `python -B spacing04/press.py $t`。保留各次测量及七档行程结果。↑ 会同步激活点阵，其他三键只改变自身。原生测试不联网，不修改已安装应用。
