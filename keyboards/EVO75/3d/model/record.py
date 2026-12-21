from pathlib import Path
import json
here=Path(__file__).resolve().parent
j=here.parent/'review'; v=here.parents[1]
plan=json.loads((j/'plan.json').read_text(encoding='utf8'))
sources=json.loads((v/'originals/sources.json').read_text(encoding='utf8'))
def record(k,ref,path,note,limits=None):
 row=plan['checks'][k]
 row.update(source='../../'+sources[ref]['path'] if ref in sources else ref,proof=path,observed=note,state='fit' if limits else 'pass')
 if limits:row['uncertainty']=limits
for label,ref,position,bucket,shape,look,limit in [
 ('top','s08','top','fields','上盖内边环绕六个键区，灯效组件单开孔。','Delete 与灯窗之间的壳筋保留，最右一组键区小窗边缘未越界。',None),
 ('bottom','s02','bottom','fields','中央配重有外侧窄沉台，四个圆脚中间向内凹。','脚垫共面。两排脚垫宽度不同，空心字朝正下方阅读，背后 USB 投影在右。','肩线、沉台深度和壁厚按图估算，脚垫环面微字未重建。'),
 ('front','04','south','edges','前脸外轮廓整面连续，短边收圆。','无假横缝，Space 及两侧下缘与前梁分离。','无同色正交前照，前缘小圆角按斜视图估计。'),
 ('rear','ref04','north','edges','后视开口位于右侧，双槽位于同一台面。','从后看左为圆形拨杆，右为 USB-C，后壳向下收进。','端口与沉槽按规格图比例定位。'),
 ('left','kbdp00','sideL','edges','上盖左端从后向前下降，底座中段平直。','Esc 侧弧和前沿相接，两枚脚垫底端齐平。','参考照片存在透视，曲线半径未实测。'),
 ('right','ref01','sideR','edges','转到右面观察时前低后高，下壳在后侧圆润内收。','同宽对照下外轮廓接近，模型的后排键帽投影略高，前脚可见。','按其他颜色同型号侧面比形，帽高取库内 Cherry 轮廓。'),
 ('front-left','04','sw','corners','左 Ctrl 外窄磨边绕角顺接。','Ctrl 和 Super 之间的缝隙延伸到前框内缘，角部未见断口。','圆角来自正投影描线。'),
 ('front-right','61','se','corners','右方向键角外线同一高度延续，灯效窗未与方向键相通。','星芒键外侧和右侧外框之间仍有侧梁，前角无跳阶。','角部斜视细节借用异色图核实。'),
 ('rear-left','60','nw','corners','后外缘绕 Esc 连至 F 区，三列灯窗可见。','Esc 与左窗之间留有实心框筋，侧圆弧延伸到后脸。','外缘圆角和最高点高度为估值。'),
 ('rear-right','s08','ne','corners','Delete 开口独立，后缘圆角连续弯向右边。','从右后看没有在 Delete 侧壁开 USB，接口在另一侧后肩。','无同色近距离正后斜照片。'),
 ('keybed','s08','keybed','fields','拆帽后分件图保留轴芯、外壳、大键导柱及钢丝位置。','80 个常规轴位。右 Alt 后是 Fn，方向区另设独立按键，灯键不占普通轴位。','轴体与卫星轴基于外观示意，内部电气结构没有测绘。')]:
 record('drawing/'+label,ref,bucket+'.png',position+' 行分色与深度。'+shape,limit)
 record('model/'+label,ref,position+'-beauty.png',look,limit)
record('model/export','../model/EVO75-Tyrian.step','assembly.json','STEP 回读为 50 个实体。GLB 回读 391 个网格实例。80 键编码、材质贴图、四脚同高和桌面倾角校验完成。')
record('detail/starburst','61','star-beauty.png','四角短槽与中部环形透光圈分离，右侧三段小窗和 EVO 独立铭牌可见。','外圈透镜细纹与灯内光学结构做了简化。')
record('detail/light-guide','60','guide-beauty.png','每侧三列十一排通孔，孔后有独立导光片，F1 边沿与盖板留有间距。','孔数据顶图，导光片厚度、孔径按图拟合。')
record('detail/weight','s01','bottom-beauty.png','灰色镜面配重有内框、左右点阵、分隔线及右下字标。','用表面纹理和粗糙度表达蚀刻，未实际切进 STEP。')
record('detail/port','13','port-beauty.png','圆角沉台包围拨杆和 USB-C，舌片与端子在接口内侧。','槽深和端子为外观估计。')
record('material/lock','iterations/03/typing-beauty.png','typing-beauty.png','同 1140 × 550 画幅，前后边缘及 Esc 和控制键位置保持，打字视角使用透视相机。')
record('material/look','04','../../../../../../EVO75-Tyrian-Compare.png','上壳紫色比参考顶图暗。配重右侧反光与留白对照清楚，键帽双色及粉色 Enter 可辨。','颜色来自产品图，铝件光泽、砂纹和反射随照明变化。')
record('material/holdout','ref01','sideR-beauty.png','右侧轮廓与异色侧图比较，过渡下收，侧面大块高光无硬截线。','只对比形状及高光走向。')
plan['checks']['model/export']['metrics']=[dict(file='assembly.json',path=path,max=threshold,unit=unit,basis=basis) for path,threshold,unit,basis in [
 ('stepIntersections',0,'pairs','50 件外观 CAD 相交体积大于 0.0001 立方毫米的对数'),('widthErrorMm',.001,'mm','GLB 回读宽度与输入名义宽度的差异，仅检验单位换算'),('footSpreadMm',.002,'mm','回读四个脚垫相对桌面的高度差，不计实际橡胶形变')]]
(j/'assessment.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf8')