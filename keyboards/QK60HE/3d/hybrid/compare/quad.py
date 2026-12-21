"""Prepare the locked 4:3 photo sensor crops for four-corner inspection."""
from pathlib import Path
import json, sys
from PIL import Image
here = Path(__file__).resolve().parent.parent
folder = Path(sys.argv[1])
def read(p):
    return json.loads(p.read_text(encoding="utf8"))
cameras = {**read(here/'crosschecks.json'), **read(here/'survey/cameras.json')}
def save_json(name, obj):
    (folder/(name+".json")).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf8')

# Each row uses one photo, one immutable calibration and a single crop.
views = [
 ('esc','左后角 · 铭牌端面','esc','esc-detail',[0,211,344,227],'badge'),
 ('rear','右后角 · 上下壳','owner-rear','rear',[46,338,246,162],'backPanel'),
 ('ctrl','左前角 · 侧梁斜缝','side-left','left',[670,329,330,218],'left'),
 ('fn','右前角 · 三件交界','handheld','front-right',[565,476,249,164],'rightFront'),
 ('escTop','左后角 · Esc','owner-deck','top',[25,232,191,135],'top'),
 ('backTop','右后角 · 退格','owner-deck','top',[749,232,191,135],'top'),
 ('ctrlTop','左前角 · Ctrl','owner-deck','top',[9,503,191,135],'top'),
 ('fnTop','右前角 · Fn','owner-deck','top',[760,509,191,135],'top'),
 ('escSide','左后角 · 侧窗与接头','side-left','left',[124,260,326,233],'left'),
 ('rearSide','右后角 · 边框内沿','owner-deck','top',[781,227,168,174],'top'),
 ('ctrlFace','左前角 · 正面','owner-front','front',[25,372,202,132],'front'),
 ('ctrlZoom','左前角 · 斜撑端部','side-lit','side-lit',[710,235,290,213],'left')]
(folder/'photo').mkdir(parents=True,exist_ok=True)
data=[];manifest=[]
for name,label,code,pic,rect,light in views:
    x,y,w,h=rect
    with Image.open(here.parent.parent/'originals'/'owner'/(pic+'.jpg')) as im:
        assert im.width*3==im.height*4 and x+w<=1000 and y+h<=750
        scale=im.width/1000
        im.resize((1060,round(1060*h/w)),Image.Resampling.LANCZOS,box=tuple(n*scale for n in (x,y,x+w,y+h))).save(folder/'photo'/(name+'.png'))
    cam=cameras[code]
    info={key:cam[key] for key in ('position','direction','up','fov')}
    manifest.append(dict(view=name+'.png',camera=dict(**info,sensor=[1000,750],crop=rect,light=light,width=1060)))
    data.append(dict(id=name,title=label,camera=code,photo=pic))
save_json('views',data)
save_json('manifest',manifest)
save_json('spot',[manifest[i] for i in (0,2,3,5,8,9,11)])
