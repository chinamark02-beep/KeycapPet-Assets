"""Run with the staged native verifier and the rest images from perspective/verify.py."""
from pathlib import Path
import json,subprocess,sys
from PIL import Image
import numpy as np

t=Path(sys.argv[1])
ex=t/'verified'
p=ex/'assets/keyboards/qk100mk2-silver'
bits=t/'press'
bits.mkdir(exist_ok=True)
checks={}
for pose in ['typing','top']:
 views=json.loads((p/'baked'/pose/'view.json').read_text('utf8'))
 off=np.asarray(Image.open(t/'native'/f'stock-silver-{pose}.png').convert('RGBA'))
 panel=views['panel']
 for code in ['Delete','PageUp','PageDown','ArrowUp']:
  sets=next(c['frames'] for c in views['keys'] if c['code']==code)
  assert (code in panel['codes'])==(code=='ArrowUp')
  allx=[]
  for n in range(1,7):
   f=bits/(pose+'-'+code+str(n)+'.png')
   subprocess.run([str(ex/'KeycapPet.exe'),'--self-test-view',str(p),pose,str(f),'1680','color','100',code+'='+str(n),'off','0'],check=True,timeout=40)
   nxt=np.asarray(Image.open(f).convert('RGBA'))
   diff=(nxt!=off).any(axis=2)
   count=int(diff.sum())
   for s in (0,n):
    _,_,wi,he,x,y=sets[s]
    diff[y:y+he,x:x+wi]=False
   keyPixels=count-int(diff.sum())
   assert keyPixels>20,(pose,code,n)
   screenPixels=int(diff.sum())
   if code=='ArrowUp':
    x,y,wi,he=(panel[k] for k in ('x','y','width','height'))
    assert screenPixels>0
    diff[y:y+he,x:x+wi]=False
   assert not diff.any(),(pose,code,n,diff.sum())
   allx.append(dict(key=keyPixels,dotMatrix=screenPixels,other=int(diff.sum())))
  checks[pose+'-'+code]=allx
  print(pose,code,allx[-1])
(t/'pressed.json').write_text(json.dumps(checks,indent=2),'utf8')
