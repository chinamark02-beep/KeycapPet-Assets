# EVO75 · B 版外壳图层

KeycapPet 1.12.2 使用六套原配 Blender 场景输出静态机身。冰蓝五个装配的固定几何和相机一致，复用同一套机身。只替换 10 个已有装配各 5 张 case.png，保留 80 个键位的七段行程、纹理图集、机位以及菜单。设计狗与局部混搭均属离线试装。

bake.py 读取 cameras.json 中实际原生机位的矩阵和投影。坐标来自相应 author 采集的 geometry.json。Cycles 隐藏键帽、轴芯、桌面和背景板对相机的可见性，仍计算它们的遮光与反射。compile.cjs 对齐原生边缘覆盖率，超过容限的相机会报错。重新运行传统 Three.js 烘焙时，最后应再次登记本目录的成品，防止旧外壳覆盖定稿。

从工作区根目录执行，需有 outputs/EVO75-Finish-B/blend 下的六个原配工程。校验使用独立的 work/evo-b-app 目录。原生比较需要 work/menu112/samples 中的历史参考。首次在不同机器重新制作时应使用独立的 staging 目录，保留历史原始轮廓。

    $native = 'outputs/KeycapPet/library/keyboards/EVO75/3d/finish-b/native'
    blender -b --factory-startup --python-exit-code 2 --python "$native/bake.py" --
    node "$native/compile.cjs"
    python -B "$native/register.py"
    python -B "$native/selftest.py" approved
    python -B "$native/register.py" --apply

validation.json 保存了 50 个视角的模型来源及图层摘要。源资产、已安装资源与从安装包解出的文件均用原生 --self-test-view 命令核验。
