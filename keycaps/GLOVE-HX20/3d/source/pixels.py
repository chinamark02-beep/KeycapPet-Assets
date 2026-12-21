from pathlib import Path
from PIL import Image
import numpy as np, json
O=Path('outputs/HX20-EVO75')
read=lambda p:json.loads(p.read_text('utf8'))
d=read(O/'layouts.json')
audit=read(O/'check/blend-audit.json')
assert len(audit)==6
result={}
for tag in d['variants']:
 points=read(O/f'check/{tag}-typing-on.json')
 assert points==read(O/f'check/{tag}-typing-off.json')
 for v in ['left','typing','macro','enter']:
  for state in ['off','on']:
   f=O/f'images/{tag}-{v}-{state}.png'
   im=Image.open(f)
   assert im.size==((2420,1180) if v in ('typing','left') else (1800,1184))
   im.verify()
 off,on=[np.array(Image.open(O/f'images/{tag}-typing-{s}.png').convert('RGB'),dtype=float) for s in ['off','on']]
 def measure(q):
  x,y=map(round,q);return np.median((on-off)[y-2:y+3,x-2:x+3,0])
 heat=[measure(obj['top']) for obj in points.values() if 'top' in obj]
 wall=[measure(obj['wall']) for obj in points.values() if 'wall' in obj]
 assert len(heat)==audit[tag]['windows']
 assert sum('top' in points[c] for c in d['fixed'])==46
 print(tag,len(heat),np.round(np.percentile(heat,[0,50,100])),np.round(np.percentile(wall,[0,50,100])))
 result[tag]={'lit_caps':len(heat),'red_channel_delta_top':np.percentile(heat,[0,50,100]).tolist(),'red_channel_delta_front':np.percentile(wall,[0,50,100]).tolist()}
 assert min(heat)>35 and min(wall)>75
(O/'check/window-test.json').write_text(json.dumps(result,indent=2),'utf8')
