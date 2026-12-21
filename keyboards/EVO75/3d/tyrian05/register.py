"""Copy validated native Tyrian sprites into the checkout and exercise package collection."""
import os,sys,json,shutil,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
app=here.parents[4]
out=app.parent
work=out.parent/'work/tyrian05'
os.environ['KP_NATIVE_OUT']=str(work/'approved')
sys.path[:0]=[str(app/'tools'),str(app/'src/three/blue/native')]
from register_studio import inspect_package
from keyboard_assets import assemblies,collect
from report import record
from finalize import read,ROOT
key='evo75-tyrian'
stage=ROOT/'addons'/key
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def write(path,value):path.write_text(json.dumps(value,indent=2,ensure_ascii=False),'utf8')
if __name__=='__main__':
 board,caps,item=next(x for x in assemblies() if x[2]['id']==key)
 assert item['combination']=='stock-tyrian'
 assert inspect_package(stage,item['menu'],'stock-tyrian','EVO75-Tyrian')==item
 author=next(it for it in read(ROOT/'author/catalog.json') if it['id']==key)
 check=record(author)
 assert check['sha256']==read(out/'EVO75-Tyrian05/check/audit.json')['preview']
 assert check['minMarginPx']>=4 and max(check['maxIdleMeanRGB'],check['maxChordMeanRGB'])<1
 proj=board/'3d/builds/stock-tyrian'
 paths=[Path('layout.json')]+[Path('baked')/view/f for view in item['capabilities']['views'] for f in ('case.png','atlas.png','view.json')]
 changes=[f for f in paths if sha(proj/f)!=sha(stage/f)]
 assert all(f.suffix=='.png' for f in changes)
 backup=work/'prior-build'
 if not backup.exists():shutil.copytree(proj,backup)
 assert all(sha(proj/f) in (sha(backup/f),sha(stage/f)) for f in paths)
 ready=work/'collected'/key
 if ready.exists():
  assert not changes and all(sha(ready/f)==sha(stage/f) for f in paths)
 else:
  try:
   for f in changes:shutil.copy2(stage/f,proj/f)
   collect(board,caps,item,ready)
   assert all(sha(ready/f)==sha(stage/f) for f in paths)
  except BaseException:
   for f in changes:shutil.copy2(backup/f,proj/f)
   raise
 check['resources']={str(f):{'before':sha(backup/f),'after':sha(ready/f)} for f in paths}
 write(here/'native-validation.json',check)
 print(check['source'],check['visible'],check['maxChordMeanRGB'],len(changes),'updated')
