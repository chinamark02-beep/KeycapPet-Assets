# 土酱飞鸟 · Flying Bird

按用户提供的 `originals/土酱飞鸟.png` 重绘。直接打开 [三维预览](3d/preview.html) 查看整套，或导入 [GLB](3d/model/tut-flying-bird.glb)。模型嵌有图案和材质，可离线使用。

- 173 颗分为主区 87、数字区 17、兼容键 28、独立空格 5、个性键 36。6 颗素面空格没有印花，其余 167 颗的顶面图形存于 `2d/art`。
- 五线谱双燕为默认回车，Y、F、L 有飞鸟副图案。默认乳白色 6.25U 空格，同套包含透色空格、分裂空格、阶梯大写锁定、ISO 回车与多种行高的导航键。
- 外形采用库内 Cherry 高度 CAD 模板，键距 19.05 mm。由后向前按 R4、R4、R3、R2、R1、R1 编排。`qk100-map.json` 将 QK100 MK2 的 100 个实际键位映射到独立零件，调用 End4、Delete4、PageUp3、PageDown2 和 1U Fn1。生成时逐键检查行高、宽度和纵向跨度。
- 乳白、米杏、浅蓝和天蓝按图近似取色。主区使用细砂哑光 PBT 的外观假设，透色增补使用独立透射遮罩。树脂类型、色值和透射率没有经过实物测定。小尺寸手写字标、燕子和花叶按可辨识轮廓重绘。
- `build_kit.cjs` 输出清单和路径化 SVG，依赖 Node 与 @napi-rs/canvas。库内 `tools/keycaps/build.py` 配合 `3d/finish.json` 输出模型。`tools/keycaps/verify.py` 配合 resvg 检查外形、UV、印花、透射与零件碰撞，结果见 [验证记录](3d/verification.json)。
