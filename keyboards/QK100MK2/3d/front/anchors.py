"""Front landmark comparison, direction and projection only. Not a dimensional inspection."""
from pathlib import Path
from hashlib import sha256
import json,math
from PIL import Image
root=Path(__file__).resolve().parent
src=root.parents[1]/'originals/official/25.jpg'
assert Image.open(src).size==(4608,3072)
# Local preview coordinates. Entire comparison uses ONE scale per axis and one origin.
# Original pixel u=460+2.5x, v=895+2.5y. The manufacturer's graphic cuts off the near edge.
centres={
 'display.lens':(123,339.5),'control.0':(80.5,502),'control.1':(119.5,502),
 'pixel.0':(106.5,614.5),'pixel.24':(161.5,668),
 'grid.pill':(156.5,700),'touch.surface':(365,167),
 'level.0':(225.5,131),'level.8':(404,131)}
# Outer edges and observed key spacing in number pad. Origin = back right.
sx=2.5*(654.5-267)/(19.05*3)
sy=2.5*(805-289)/(19.05*4)
def proj(x,y):return [460+750*2.5+(x-415.05)*sx,895+30*2.5+y*sy]
raw=(root/'panel.json').read_bytes()
data=json.loads(raw)
boxes={q['name']:q['box'] for q in data['parts']}
pairs=[]
for name,(x,y) in centres.items():
 a,b,_,c,d,_=boxes[name]
 observed=[460+2.5*x,895+2.5*y]
 model=proj(.5*(a+c),-.5*(b+d))
 pairs.append(dict(part=name,original=observed,projected=[round(v,2) for v in model],pixelError=round(math.dist(observed,model),2)))
peak=max(pairs,key=lambda r:r['pixelError'])
result=dict(reference=sha256(src.read_bytes()).hexdigest(),geometry=sha256(raw).hexdigest(),
 method='Manual source centres. Scale by numpad 19.05 mm pitch, align back and right tangents. 25.jpg is a secondary official image of another finish. Manufacturer views may share geometry. No machining tolerance inferred.',
 scaleXY=[sx,sy],landmarks=pairs,peak=peak,rms=round(math.sqrt(sum(p['pixelError']**2 for p in pairs)/len(pairs)),2))
(root/'anchors.json').write_text(json.dumps(result,indent=2),'utf8')
print(sx,sy,result['peak'],result['rms'])