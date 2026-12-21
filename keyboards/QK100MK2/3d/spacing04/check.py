"""Run after inspect.cjs. Verify measured skirt edges and full-stroke plan clearances."""
from pathlib import Path
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import sys, json, cv2, numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'studio'))
from solid import path, rect
from datums import PITCH
read=lambda p:json.loads(p.read_text('utf8'))
w=Path(sys.argv[1])
data=read(w/'detail/measure.json')
all_views=data['report']
assert len(all_views)==10
keys=read(root.parent/'studio/layout.json')['keys']
cad=read(root.parent/'studio/panel.json')
regions=[rect(*r) for r in cad['regions'][:7]]+[cad['main']]
outlines=[path(r,0) for r in regions]
def limits(view):
 gaps=view['gaps']
 return dict(gaps=gaps,extra=max(abs(g-gaps[6]) for g in gaps[:4]),
             fnError=abs(gaps[-1]-gaps[6]-PITCH/2),
             arrowError=max(abs(g-gaps[6]) for g in gaps[4:6]))
m={name:limits(row) for name,row in all_views.items()}
a=all_views['new']
for name,row in all_views.items():
 if name=='old':continue
 assert row['coords']==a['coords']
 assert max(m[name][q] for q in ('extra','fnError','arrowError'))<.001
assert m['old']['extra']>2
X=lambda code:a['coords'][code][0]
col=max(abs(X(c)-X('Delete')) for c in ['Home','PageUp','PageDown','ArrowDown','ArrowUp'])
assert col<.001 and X('ArrowRight')==X('End')
clearance={}
for k in keys:
 c=k['code']; x,y=a['coords'][c]
 assert [x,y]==[k['x'],k['y']]
 # Rectangular XY envelopes with the original bottom corner radius.
 x1,x2=a['bounds'][c]
 size=PITCH*k['v']-.95
 assert abs((x2-x1)-(PITCH*k['u']-.95))<.0001
 region,=[i for i,points in enumerate(regions) if cv2.pointPolygonTest(np.float32(points)[:,:2].copy(),(x,y),False)>0]
 key=path(rect(x1,y-size/2,x2-x1,size,.41),0)
 test=BRepExtrema_DistShapeShape(key,outlines[region])
 assert test.IsDone() and test.Value()>.1,c
 clearance[c]=round(test.Value(),4)
assert len(clearance)==100
for n in ('stock-silver','stock-blue','stock-pink','ancore-light'):
 source=w/'builds'/n
 led=read(source/'baked/leds.json')['keys']
 runtime=read(source/'layout.json')['keys']
 assert len(led)==len(runtime)==len(keys)
 for k,l,t in zip(keys,led,runtime):
  assert l['code']==k['code']==t['code']
  assert l['x']==t['centerXmm'] and l['z']==t['centerZmm']
  assert max(abs(l['x']+207.525-k['x']),abs(l['z']+65.405-k['y'])) < .0001
controls=read(root.parent/'studio/travel.json')
assert max(q['worst'] for q in controls.values())==0
result=dict(pairs=data['pairs'],variants=m,colError=col,minClearance=min(clearance.values()),
            profileToWindow=clearance,oldPanelRMS=read(root/'centered-anchors.json')['rms'],
            panelRMS=read(root.parent/'studio/anchors.json')['rms'],
            stepOverlaps=len(read(root.parent/'studio/check.json')['overlaps']))
print(m['new'],result['minClearance'],result['panelRMS'])
(w/'gap-check.json').write_text(json.dumps(result,indent=2)+'\n','utf8')
