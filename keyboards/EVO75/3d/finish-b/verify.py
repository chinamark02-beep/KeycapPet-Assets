"""Validate Blender delivery against the source models, intended mix and B targets."""
from pathlib import Path
import hashlib,json,struct,shutil
from PIL import Image
from coatings import finishes
home=Path(__file__).resolve().parent
work=Path('work/evo-finish-b')
out=Path('outputs/EVO75-Finish-B')
check=out/'check'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def split(p):
 raw=p.read_bytes()
 assert struct.unpack_from('<I',raw,8)[0]==len(raw)
 end=20+struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:end]),raw[end:],hashlib.sha256(raw).hexdigest()
kits=read(work/'mixes.json')
shutil.copyfile(work/'mixes.json',check/'mixes.json')
result={}
for label, in read(home/'catalog.json'):
 color=label.split('-')[1]
 rgb,lower,metal,rough,*optics=finishes[color]
 recorded=read(check/(label+'.pbr.json'))
 base=read(check/('EVO75-'+color+'.pbr.json'))
 assert base['materials']==recorded['materials'] and recorded['optics']==base['optics']==optics,label
 old,b0,s0=split(work/'inputs'/(label+'.glb'))
 new,b1,s1=split(out/'models'/(label+'.glb'))
 assert s0==recorded['source'] and s1==recorded['output']
 assert b0==b1
 assert new['nodes']==old['nodes']
 for mat in old['materials']:
  if mat['name'] in recorded['materials']:mat['pbrMetallicRoughness']=recorded['materials'][mat['name']]
 assert old==new,label
 keys={n['name']:n['extras'] for n in new['nodes'] if n.get('extras',{}).get('role')=='key'}
 assert len(keys)==80
 if label[6:] in kits:
  mix=kits[label[6:]]
  assert mix['hashes'][label+'.glb']==s0
  assert set(mix['replacedKeys'])=={k for k,v in keys.items() if v.get('kit')==mix['kit']}
  assert set(keys)==set(mix['stockKeys'])|set(mix['replacedKeys'])
 info=read(check/(label+'.json'))
 assert info['cameras']['left']['ortho']==info['cameras']['typing']['ortho']==0
 views=[]
 for img in (out/'images').glob(label+'-*.png'):
  shot=img.stem[len(label)+1:]
  if shot not in info['cameras']:continue
  view=info['cameras'][shot]
  with Image.open(img) as im:
   assert im.size==(view['width'],view['height'])
   im.verify()
  views.append(shot)
 assert set(views)==({'left','typing','novelty'} if label[6:] in kits or label in ('EVO75-ice-stock','EVO75-sage-stock') else {'left','typing'} if label.endswith('-stock') else {'left','typing','match'})
 result[label]=dict(keys=len(keys),poses=sorted(views),finish=color,geometry='unchanged',textures='unchanged',blend=hashlib.sha256((out/'blend'/(label+'.blend')).read_bytes()).hexdigest())
print('VERIFIED',len(result),'scenes',sum(len(v['poses']) for v in result.values()),'images')
(check/'verified.json').write_text(json.dumps(result,indent=2),'utf-8')
