"""Freeze a single full-sensor camera and crop per shot, shared by both builds."""
from pathlib import Path
import json, sys, hashlib
from PIL import Image
here=Path(__file__).resolve().parent
out=Path(sys.argv[1])
for name in ('A','B','photo'): (out/name).mkdir(parents=True, exist_ok=True)
def read(file): return json.loads(file.read_text(encoding='utf-8'))
cameras={**read(here/'crosschecks.json'), **read(here/'survey/cameras.json')}
# id, view, image, crop, studio, caption, inspection region, contact sheet
shots=[
 ('overall','handheld','front-right',[15,215,957,433],'rightFront','整机 · 右前','先看整体比例，再看空格下沿、短孔与侧梁的过渡。',False),
 ('nose','handheld','front-right',[572,492,190,147],'rightFront','右前角 · Fn','短孔内壁、三角窗和前角双沉孔。',True),
 ('left','owner-front','front',[32,385,193,111],'front','左前角 · Ctrl','斜边孔口、长槽端点及前梁的回折。',True),
 ('badge','esc','esc-detail',[0,218,266,176],'badge','左后角 · Esc','铭牌端面沿外框转折，留意底座和边界的高差。',True),
 ('port','owner-rear','rear',[694,352,301,154],'backPanel','后脸 · 接口','USB-C 孔口、凹槽和端部螺钉。',True),
 ('cheek','side-lit','side-lit',[701,246,299,210],'left','左侧 · 前端','侧视校验两颗螺钉、三角窗和前梁交界。',False),
 ('deck','owner-deck','top',[14,225,944,411],'top','整机 · 俯视','核对铭牌与按键区相对位置、前后梁与四角。',False),
 ('inlay','owner-deck','top',[30,225,291,112],'top','左上梁 · 铭牌','补看铭牌右端和数字 3 之间的接缝。',False),
 ('rr','owner-rear','rear',[45,348,232,157],'backPanel','右后角 · 外侧','翻到后脸检查下层板、后梁和螺钉。',False),
 ('rrtop','owner-deck','top',[757,222,189,117],'top','右后角 · 内侧','沿 Backspace 和框内缘查看上梁转折。',False),
 ('front','owner-front','front',[36,320,937,166],'front','前脸 · 全宽','对比两端孔、连续长槽和前梁宽度。',False),
 ('rear','owner-rear','rear',[54,345,944,159],'backPanel','后脸 · 全宽','检查槽线走向和两组螺钉。',False),
 ('side','side-left','left',[109,238,891,337],'left','左侧 · 全长','检查侧梁上下层次、视窗和锁扣。',False),
 ('base','owner-base','underside',[49,173,946,451],'rear','底面 · 配重','核对配重板镂空、四扇窗、镜面衬片与外圈接缝。',False)]
views=[]; manifest=[]
for key,view,image,rect,light,title,focus,featured in shots:
 cam=cameras[view]
 x,y,w,h=rect
 width=1720 if w>500 else 968
 height=round(width*h/w)
 with Image.open(here.parent.parent/'originals'/'owner'/(image+'.jpg')) as im:
  if image=='underside': im=im.transpose(Image.Transpose.ROTATE_270)
  assert im.width*3==im.height*4 and x+w<=1000 and y+h<=750
  r=im.width/1000
  im.resize((width,height), Image.Resampling.LANCZOS, box=tuple(p*r for p in (x,y,x+w,y+h))).save(out/'photo'/(key+'.png'))
 views.append(dict(id=key, title=title, focus=focus, featured=featured))
 manifest.append(dict(view=key+'.png',camera=dict(position=cam['position'], direction=cam['direction'], up=cam['up'], fov=cam['fov'], sensor=[1000,750],crop=rect,light=light,width=width)))
for key,data in [('views',views),('manifest',manifest),('quick',manifest[1:6]+[manifest[7]])]:
 (out/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('camera manifest',hashlib.sha256((out/'manifest.json').read_bytes()).hexdigest())
