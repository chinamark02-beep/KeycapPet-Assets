"""Validate locked geometry and pack only finished assets."""
from pathlib import Path
import hashlib,json,zipfile,struct,shutil
from PIL import Image
root=Path('outputs/EVO75-Hose')
work=Path('work/ice-hose')
check=root/'check'
read=lambda path: json.loads(path.read_text(encoding='utf-8-sig'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
assets=read(Path(__file__).with_name('catalog.json'))
verified=read(check/'fit/verified.json')
reopened=read(check/'reopen.json')
real=read(work/'viewer/tested.json')
raw=Path(__file__).resolve().parents[2]/'originals'
src=read(raw/'anodized/sources.json')
deltas=read(check/'coating.json')['sRGB']
rows={}
def parse(path):
 b=path.read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[20+n:]
cams=read(check/'EVO75-ice.json')['cameras']
for label,cn,en in assets:
 k=label[6:]
 assert sha(raw/src['variants'][k]['file'])==src['variants'][k]['sha256']
 assert verified[k]['file']==sha(root/'models'/(label+'.glb'))
 assert verified[k]['mounts']==real[k]['n']==reopened[label]['keys']==80 and reopened[label]['packed']==85
 assert read(check/(label+'.json'))['cameras']==cams
 model=root/'calibrated'/(label+'.glb')
 rig=read(check/'calibrated.json')[k]
 assert sha(model)==rig['output']
 original,m0=parse(root/'models'/(label+'.glb'))
 current,m1=parse(model)
 assert m0==m1
 for mat in original['materials']:
  if mat['name'] in rig['changed']:mat['pbrMetallicRoughness']=rig['changed'][mat['name']]
 assert original==current
 for tag in ['left','front','typing','match','novelty','detail']:
  with Image.open(root/'images'/(label+'-'+tag+'.png')) as image:
   assert image.size==(cams[tag]['width'],cams[tag]['height'])
   image.verify()
 def compare(run):
  a=deltas[k][run];b=deltas[k]['reference']
  return {zone:[round(sum(i[j]-ref[j] for i,ref in zip(a[zone],b[zone]))/len(a[zone]),2) for j in range(3)] for zone in b}
 rows[k]={'model':label,'name':cn,'finish':en,'reference':src['variants'][k]['url'],'calibratedGLB':sha(model),'blend':sha(root/'blend'/(label+'.blend')),'keyCount':real[k]['n'],'RGBMeanDeltaFromReference':compare('final'),'upperRailBefore':compare('baseline')['top rail'],'row':verified[k]['row'],'fit':verified[k]['adaptedProfiles']}
 print(k,rows[k]['RGBMeanDeltaFromReference']['top rail'])
(check/'report.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf8')
shutil.copy2(work/'viewer/tested.json',check/'viewer.json')
paths=[root/'Gallery.html',root/'Preview.html',root/'Readme.txt',root/'Compare.png',root/'Ice.png']
for d in ['calibrated','blend','images','check']:
 paths.extend(sorted(p for p in (root/d).rglob('*') if p.is_file()))
archive=root/'EVO75-Rubber-Hose.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
 for p in paths:z.write(p,p.relative_to(root).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 print(archive,len(z.namelist()),round(archive.stat().st_size/1e6,1),'MB')
