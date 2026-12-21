"""Regression tests against real native compositing, without running the keyboard listener."""
import sys,subprocess,json,os,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
root=Path('work/evo-b-app')
app=Path(__file__).resolve().parents[6]
exe=app/'src/native/KeycapPet.exe'
profiles=json.loads((root/'staged.json').read_text('utf8'))
old=Path('work/menu112/samples')
where=root/'approved/addons'
mode=sys.argv[1]
if mode=='installed':
 exe=Path(os.environ['LOCALAPPDATA'])/'Programs/KeycapPet/KeycapPet.exe'
 where=exe.parent/'assets/keyboards'
if mode=='packed':
 exe=root/'verified/KeycapPet.exe'
 where=exe.parent/'assets/keyboards'
out=root/mode/'samples'
out.mkdir(exist_ok=True,parents=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def test(job):
 key,view=job
 folder=where/key
 now=folder/'baked'/view
 data=profiles[key]['views'][view]
 for field,name in [('atlas','atlas.png'),('case','case.png'),('data','view.json')]:
  assert sha(now/name)==data[field],(key,view,name)
 steps=['chord','rest'] if mode=='approved' else ['chord']
 for step in steps:
  name=key+'-'+view+'.png'
  dest=out/(('rest-' if step=='rest' else '')+name)
  command=[exe,'--self-test-view',folder.resolve(),view,dest.resolve(),'820','tone','100','KeyA=6,Space=4,Enter=3' if step=='chord' else '-','off']
  subprocess.run(command,check=True,timeout=60,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  with Image.open(dest) as result:
   if step=='chord':
    with Image.open(old/name) as ref:assert ref.getchannel('A').tobytes()==result.getchannel('A').tobytes(),name
    if mode!='approved':assert sha(dest)==sha(root/'approved/samples'/name)
    chord=sha(dest)
   elif view!='rear':assert sha(dest)!=chord
 return (key+'/'+view,chord)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as pool:
  checks=dict(pool.map(test,[(key,view) for key in profiles for view in profiles[key]['views']]))
 assert len(checks)==50
 (root/mode/'native.json').write_text(json.dumps(checks,indent=2),'utf8')
 print('PASS',mode,len(checks),'views | atlas, camera data, compositor and alpha')
