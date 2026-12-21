# QK100 Mk2 × TUTKEYS 试装

两份离线预览共用原有 QK100 Mk2 机身及摄影棚，保持主光、条形灯、反光板、面板内容和曝光一致。打字视角为相对桌面 56° 透视，俯视为正交，右前、左前、后下方为透视。渲染时读取各套最终 GLB，使用原始键面纹理、行剖面、微表面与清漆。模型以米为单位导出，装入本机身时转为毫米，沿 X 轴转 90°，裙口相对面板定位。静帧中时钟和点阵固定，交互查看时可以旋转和试按。试装不写入桌宠菜单。

| 机身 | 选配 | 取键依据 |
| --- | --- | --- |
| 海蓝 | [硬地](base-mapping.json) | 蓝空格、白箭头、荧光绿 Esc 及回车，Fn 用 1 U 增补。End、Delete、PgUp、PgDn 采用原印花和同套对应目标行的 1 U 帽形。这四键为虚拟适配 |
| 海蓝 | [硬地透色增补](rally-mapping.json) | 三色网球、透蓝回车、透绿空格、荧光方向键。其余与硬地主配列一致 |
| 亮银 | [对空六课](section6-mapping.json) | 使用套内替换导航键，Fn 的 1 U 键位用底排「カナ」 |
| 亮银 | [设计狗](designer-mapping.json) | 数字区来自独立 Num kit，End 用绿色增补，数字区 Enter 用米色，Fn 用 1 U 增补 |
| 亮银 | [管理员](admin-mapping.json) | 右侧系统键用 Menu，Fn 用 1 U 增补，保留黄色双回车和方向键 |

各映射中 code 指键盘功能，cap 指来源 GLB 节点，row 和 fitRow 分别指来源排和装机排。换帽不会更改功能。各组合均有 100 个可按键位。实物安装前仍应核对键距、增补、排高和卫星轴。

在 KeycapPet 项目上级目录，准备好项目使用的 Three.js、esbuild、Playwright 和 Chromium 后执行以下命令。构建程序读取 NODE_PATH 和 KEYCAPPET_BROWSER。

```powershell
$dir = "KeycapPet/library/keyboards/QK100MK2/3d/hardcourt"
node "$dir/build.cjs" QK100Mk2-Blue-Hardcourt.html
node "$dir/render.cjs" QK100Mk2-Blue-Hardcourt.html base rally stock
node "$dir/build.cjs" QK100Mk2-Silver-TUT.html silver
node "$dir/render.cjs" QK100Mk2-Silver-TUT.html section6 designer admin stock
node "$dir/compare.cjs" .
```
