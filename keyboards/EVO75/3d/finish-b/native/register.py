"""Update only static layers after checking all existing menu entries and 7-step motion."""
from pathlib import Path
import hashlib,sys,json,os,shutil
from PIL import Image
from collections import Counter
here=Path(__file__).resolve().parent
app=here.parents[5]
sys.path.insert(0,str(app/'tools'))
from register_studio import inspect_package
from keyboard_assets import assemblies, collect, VIEWS
stage=Path('work/evo-b-app')
def read(f):return json.loads(f.read_text('utf-8-sig'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def write(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def main(apply):
 root=stage/'approved/addons'
 changes={}
 # Replacement plates only apply to the original ten unlit assemblies.
 boardmap=[p for p in assemblies() if p[0].name=='EVO75' and p[2]['capabilities']['lighting']==['off']]
 assert len(boardmap)==10
 assert Counter(i['id'].split('-')[1] for _,_,i in boardmap)==dict(ice=5,sage=1,light=1,gold=1,basalt=1,tyrian=1)
 manifest={}
 for board,caps,i in boardmap:
  ident=i['id']
  code=ident.split('-')[1]
  key=i['combination']
  build=board/'3d/builds'/key
  pending=root/ident
  if not pending.exists():collect(board,caps,i,pending)
  assert sha(pending/'layout.json')==sha(build/'layout.json')
  views={}
  for view in VIEWS:
   rel=Path('baked')/view
   for file in ('atlas.png','view.json'):
    assert sha(build/rel/file)==sha(pending/rel/file)
   current=build/rel/'case.png'
   f=stage/'compiled'/code/(view+'.png')
   backup=stage/'prior'/ident/rel/'case.png'
   if not backup.exists():
    backup.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(current,backup)
   assert sha(current) in [sha(f),sha(backup)]
   with Image.open(backup) as old,Image.open(f) as new:
    assert old.getchannel('A').tobytes()==new.getchannel('A').tobytes()
    assert old.convert('RGB').tobytes()!=new.convert('RGB').tobytes()
   shutil.copy2(f,pending/rel/'case.png')
   changes[current]=(f,backup)
   views[view]=dict(prior=sha(backup),case=sha(f),atlas=sha(build/rel/'atlas.png'),data=sha(build/rel/'view.json'))
  assert inspect_package(pending,i['menu'],key,i['keycaps'])==i
  model=Path('outputs/EVO75-Finish-B/blend')/f'EVO75-{code}-stock.blend'
  manifest[ident]=dict(combination=key,source=model.name,sha256=sha(model),views=views)
 assert len(changes)==50
 write(stage/'staged.json',manifest)
 if apply:
  done=[]
  try:
   for dst,(f,prior) in changes.items():
    if sha(dst)==sha(f):continue
    assert sha(dst)==sha(prior)
    temp=dst.with_suffix('.pending')
    shutil.copy2(f,temp)
    os.replace(temp,dst)
    done.append(dst)
   for dst,(f,prior) in changes.items():assert sha(f)==sha(dst)
   write(here/'validation.json',manifest)
  except BaseException:
   for dst in done:shutil.copy2(changes[dst][1],dst)
   raise
 print(len(manifest),'assemblies',len(changes),'plates, verified', 'source updated' if apply else 'staged')
if __name__=='__main__':main(sys.argv[1:]==['--apply'])
