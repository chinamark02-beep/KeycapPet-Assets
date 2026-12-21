"""Record the inspected plates and numerical checks for both versions."""
import os,json
from pathlib import Path
ns=Path(__file__).resolve().parent
vs=ns.parents[1]
v=vs.parent/'EVO75'
n=v/'3d/grey04'
k=v.parents[1]/'keycaps'
out=ns.parents[5]/'EVO75-Basalt-04'
so=out.parent/'EVO75S-StarGrey'
b=v/'originals/basalt'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,a):p.write_text(json.dumps(a,ensure_ascii=False,indent=2),'utf8')
def rel(p):return Path(os.path.relpath(p,j)).as_posix()
def record(key,src,proof,expected,seen,limit='',metrics=None):
 a=doc['checks'][key]
 a.update(state='fit' if limit else 'pass',source=rel(src),proof=rel(proof),expected=expected or a['expected'],observed=seen,metrics=metrics or [])
 if limit:a.update(uncertainty=limit)
def metric(f,path,unit,maximum,why,old=None):
 a=dict(file=rel(f),path=path,unit=unit,max=maximum,basis=why)
 if old:a.update(old=old,replay=True)
 return a
def caps(stock):
 return [metric(j/'assembly-check.json',kit+'.mismatchedCaps','键',0,'GLB 每个印花与来源的颜色像素比对，空格比对底色') for kit in (stock,'Section6','Insignia')]
j=n/'review'
doc=read(j/'plan.json')
def ob(p):return out/('EVO75-Section6-'+p+'.png')
ref=b/'qwertykeys.png'
tone=read(j/'tone.json')
def err(test):return max(abs(a-b) for a,b in zip(test,tone['official']['deltaBR']))
t=dict(after=err(tone['after']['deltaBR']),before=err(tone['before']['deltaBR']))
save(j/'cast.json',t)
record('detail/frame',ref,ob('front'),'','三组中间调蓝红差由 19、16、20 改为 5、5、8。保留细亮边和左右渐暗的侧壁。','机位不同，参考点仅匹配相近明度，不能推断原厂色号。',[metric(j/'cast.json','after','sRGB 8 位级',5,'同明度区域的蓝红差偏离参考值上限，用于拦截上一版青偏色','before')])
record('detail/base',ref,ob('rear'),'','底壳腰线的亮边与上框亮度分开，镜面保留黑白反光及 Evo75 字样。','壳体曲率和镜面粗糙度根据多角度外观拟合。')
record('detail/keyset',k/'TUT-Section6/kit.json',out/'EVO75-compare.png','','对空六课 29 颗白、29 颗青、22 颗深灰。原配和主题版本各 80 颗，红色点阵与右下按钮均保留。',metrics=caps('Basalt'))
record('material/lock',out.parent/'EVO75-Grey/EVO75-Section6-front.png',out/'Before-After.jpg','','校验相机不变，外壳、轴体与键帽 391 个网格位置和几何未改。增加前方渐变反光板并降低桌面反射。',metrics=[metric(j/'assembly-check.json','Section6.changedGeometryOrPosition','个',0,'调色版不可变更实体和键帽位置')])
record('material/look',ref,ob('typing'),'','灰色前梁有明暗过渡，约束在外壳上的补光不影响原版红色金属，打字机位未检出通道为 255 的像素。','桌面和光源为棚拍模拟。')
record('material/holdout',b/'port.jpeg',ob('port'),'','从底部斜看红色滑钮的反光与 USB 开口均可辨，点阵近景独立检查了各孔。','侧后参考环境偏冷，未用该实拍做白平衡基准。')
save(j/'report.json',doc)
j=ns/'review'
doc=read(j/'plan.json')
ref=vs/'originals/star.jpg'
side=vs/'originals/features.png'
a=vs/'3d/review/assembly.json'
def shot(p):return so/('EVO75S-StarGrey-'+p+'.png')
def web(p):return j/('EVO75S-StarGrey-'+p+'-beauty.png')
fit='按 19.05 mm 键距与同系上框外形估算。商品图缺少可溯源的毫米标尺。'
port='没有星空灰同款后视实拍。接口、滑钮按 EVO75 外观估计。'
for name,pose,src,expected,seen,lim in [
 ('top','top',ref,'核对方向区、右列及 F 键分组','80 键，右列 Delete、Home、PgUp、PgDn 依次排列。两侧点阵各 3×11。',fit),
 ('bottom','bottom',ref,'核对金属底座、四脚及配重层级','曲面腰线向内收，两排脚垫相互错开，矩形配重有双线与字样。','商品图遮住左上部分，另一侧轮廓按对称估计。'),
 ('front','south',ref,'前立面不应有凸起或黑断线','前立面斜光连续，正对前方可见下壳从转角后退。',fit),
 ('rear','north',b/'port.jpeg','后部接口板与底座承接','接口与滑钮落在内收斜面，未露出游离面。',port),
 ('left','sideL',side,'左侧上梁有仰角且接桌面','下壳中截面 301 个切片单调，脚垫落在底平面。',fit),
 ('right','sideR',side,'右侧脚垫同高且后缘向内收','右侧后缘在转折后圆滑内收，足底前后相平。',fit),
 ('front-left','sw',ref,'前左内外圆角不断开','Control 外侧细黑槽转弯连续，亮边无跳变。',fit),
 ('front-right','se',ref,'右前方向区与蓝圈配合','右箭头上方可见银色边框、四角深色定位点和三段导光件。','小件轮廓由商品图拟合。'),
 ('rear-left','nw',ref,'左后 Esc 与点阵均可视','Esc 与左灯窗之间有上框，背向观察无露空。',fit),
 ('rear-right','ne',ref,'右后灯窗和 Delete 间有独立边界','右侧点阵不侵入 Delete，后梁倒角延伸至圆角。',fit),
 ('keybed','keybed',side,'取下键帽检查键盘内部可见结构','逐键显示轴体与长键平衡件。功能排间隔与键帽匹配。','轴体、平衡件与定位板沿用同系建模。内部弹片、PCB 和电池未做生产级建模。')]:
 record('model/'+name,src,web(pose),expected,seen,lim)
record('model/export',vs/'3d/review/cad.json',a,'核对 STEP 与实际 GLB 的实体及足底','回读 50 个 STEP 实体并检查了 129 对候选，391 个网格，13 种帽型，4 个脚垫共面。',metrics=[metric(a,'stepIntersections','对',0,'实体对不应相交'),metric(a,'footSpreadMm','mm',.002,'四足显示网格底面高度差上限')])
record('detail/wedge',side,web('sideR'),'核查 7° 及底面重建','GLB 整机旋转 7°。底座、配重和脚垫一共改动 11 件几何。',fit)
record('detail/frame',ref,so/'Registration.jpg','对照外框，独立测两处点阵与灯圈','以四直边拟合透视，未参与拟合的三个中心误差约 5–6.2 像素。','商品图读取的中心为人工近似，重投影误差只适用于本图。',[metric(j/'registration.json','maxHoldoutPixels','px',10,'原图键距约 100 像素，位置偏差大于约 0.1 键距须复查')])
record('detail/light',ref,shot('star'),'核查银色饰框、蓝圈与导光缝','蓝圈包裹深灰按钮，右侧三段导光可辨，点阵透出白光。','发光强度、扩散参数依视觉判断。')
record('detail/mirror',ref,shot('bottom'),'镜面高光下保留原有字标','降低镜面与刻线的同色反光，复核左右点列和 Evo75 轮廓。','脚垫环字及镜面线条用贴图近似。')
record('detail/keyset',k/'EVO75S-StarGrey/kit.json',so/'EVO75S-compare.png','前四列数字和方向键配色与参考一致','原配 56 白、17 灰、7 彩，79 张印花和空格，另外两套使用对空六课。','字标重新描摹，细小字形、键帽颜色和表面参数按图近似。',caps('StarGrey'))
record('material/lock',shot('front'),so/'EVO75S-Section6-front.png','换装保持机位、骨架与壳体不变','两次拍摄使用同一 front 相机及灯位，三种装配的网格和键位完全一致。')
d=read(j/'tone.json')
errors={name:max(abs(x-y) for part in ('rim','face') for p,q in zip(d[name][part],d['source'][part]) for x,y in zip(p,q)) for name in ('trial','final')}
save(j/'difference.json',errors)
record('material/look',ref,shot('overlook'),'检验前梁上表面和前壁的灰度及明暗方向','商品图机位左暗右亮，六个区域的各通道中位数最大差为 '+str(errors['final'])+'。','仅比较同一取景下的采样区域，非色卡测量。',[metric(j/'difference.json','final','sRGB 8 位级',10,'六处区域最大绝对偏差，检出左亮右暗的试片','trial')])
record('material/holdout',vs/'originals/jd-star-grey.png',shot('left'),'从相反方向辨认前梁、彩色键和边框','左前透视可分辨金属亮边、方向区和灰色功能键，底面未穿过桌面。','参考是同机型宣传图，左侧视角为独立检查机位，没有左侧实拍。')
save(j/'report.json',doc)
