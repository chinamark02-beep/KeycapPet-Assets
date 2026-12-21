# QK100 Mk2 亮银外壳

[同机位拖动对比](../../../../../../QK100MK2-Silver/index.html) · [外壳对照图](../../../../../../QK100MK2-Silver/compare.png) · [三维预览](../../../../../../QK100Mk2-Studio.html#stock-silver) · [试装](../../../../../../QK100Mk2-Silver-TUT-Compare.html)

参考 [表面处理](../../originals/official/05.jpg)、[前斜](../../originals/official/06.jpg)、[开壳](../../originals/official/07.jpg) 和 [俯视](../../originals/official/09.jpg)。原版银色沿用粉色外壳的金属度 0.31 和粗糙度 0.44。保留导航列校正版的模型、摄影棚灯位、曝光、相机及键帽。亮银和三套银色试装使用相同的 [银色着色器](../perspective/silver.js) 与 [色表](../perspective/colors.json)。

上框、底壳和盖板采用 0.92 金属度、0.358 粗糙度。配重较暗，采用 0.89 和 0.37。根据观察方向、法线与表面位置计算柔光幕、窄条灯和暗旗的反射，近拍保留两级微粒。反射遮挡由静止键帽高度图估计，不逐帧重建。金属度、反光强度与纹理均为官图对照下的外观估计，未测量实物。

## 验收

前斜顶框旧版亮度中位数 217.3。首轮 247.3，局部过亮。第二轮 228.7，打字和俯视偏暗。第三轮 236.7，窄边欠缺遮挡。第四轮加上键帽遮挡后，中位数维持 236.7，暗端第 5 百分位由 226 降至 220。前立面中位数仍为 114.3，明暗跨度加大。亮度使用 sRGB 三通道均值，限本轮相同机位下对照。

[结果](results.json)包括掩膜内亮度的 5、50、95 百分位、各机位原生验证和交付文件哈希。[复核明细](plan.json)和[证据摘要](seal.json)对应当次导出。七视角没有投影或掩膜变化。蓝、粉原配各测两机位，最大变化为一个色阶。桌宠 5 个机位与两个宽度的 RGB 测试通过，按压测试覆盖 Delete、PgUp、PgDn、↑，每键两个机位、六个非静止行程。

## 复测

使用项目的 Node、Chrome 和 Python 依赖。先保存旧的 Studio、试装页面及 stock-silver 包到独立工作目录的 before 下。按[摄影棚说明](../perspective/README.md)构建 Studio 与银色烘焙包，按[灯效说明](../perspective/rgb/README.md)生成灯效并复测。银色单包复测可向 verify.py 添加 `--combination stock-silver`，并使用 [press.py](../spacing04/press.py) 验证按键。

在本目录运行，$t 指向本次工作目录，$out 指向对比图目录。probe.cjs 默认打开亮银，环境变量 QK_SKU 可指定 stock-pink 或 stock-blue。旧版、定稿两组的图片可单独重建。

```powershell
$poses = 'typing','front','top','rear','left','edge','detail','full','underside'
node probe.cjs "$t/before/QK100Mk2-Studio.html" "$t/base" @poses
node probe.cjs "$t/Studio.html" "$t/final" @poses
python -B radiometry.py $t base final
node sheet.cjs $t $out
Copy-Item -LiteralPath index.html -Destination $out
```

本轮完整工作目录为 work/qk100/silver05。保留四轮 a 至 d、蓝粉各自的 base 和 final 双机位、原生检查和最新试装导出时，可用 `python -B check.py $t "$t/recheck.json"` 复核。历史证明文件不随新材质重写。
