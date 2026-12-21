"""Check assembled keycap GLB against a subset of independent footprint picks (px)."""
import argparse
from pathlib import Path
from hashlib import sha256
from collections import Counter
from math import hypot
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools/keycaps'))
from verify import Model,verify
from build_kit import ROOT,REFERENCE,write

parser=argparse.ArgumentParser()
parser.add_argument('--resvg',type=Path,required=True)
parser.add_argument('--viewer-check',type=Path)
args=parser.parse_args()
file=ROOT/'3d/model/evo75-tyrian.glb'
result=verify(file,ROOT.parent,args.resvg)
doc=Model(file).doc
nodes={n['name']:n for n in doc['nodes'] if 'mesh' in n}
positions={name:(round(k['translation'][0]*1000,4),round(k['translation'][2]*1000,4)) for name,k in nodes.items()}
assert Counter(n['extras']['line'] for n in nodes.values())=={0:14,1:15,2:15,3:14,4:13,5:9}
assert hypot(positions['Space'][0]-130.96875,positions['Space'][1]-111.125)<.0001
# The numbers below are read on the skirts rather than the legends.
# Align Esc and Home, then check horizontal stagger and two-dimensional arrow offsets.
start=(188.5,702.5)
pitch=(1757.5-188.5)/15
checks={
    'F1':(371.5,703), 'F5':(816,703), 'F9':(1260.5,703),'F12':(1574.5,703),
    'Digit8':(1024.5,842.5),'KeyQ':(345.5,947),'KeyA':(372,1051),
    'KeyZ':(424,1156),'Enter':(1589,1051),'ShiftRight':(1509.5,1156),
    'ArrowUp':(1653,1155.5),'Space':(855.5,1260.5),'Fn':(1378.5,1260.5),
    'ArrowLeft':(1549,1260.5),'ArrowRight':(1757.5,1260.5)}
pairs={}
for name,pt in checks.items():
    x,y=positions[name]
    uv=[round(a+pitch*(v/19.05-.5),3) for a,v in zip(start,(x,y))]
    pairs[name]=dict(observed=pt,projection=uv,errorPx=round(hypot(uv[0]-pt[0],uv[1]-pt[1]),3))
    assert pairs[name]['errorPx']<=2,(name,pairs[name])
resolution=json.loads((ROOT/'2d/registration.json').read_text('utf8'))
assert sha256(REFERENCE.read_bytes()).hexdigest()==resolution['sha256']
result.update(sha256=sha256(file.read_bytes()).hexdigest(),pitchPx=pitch,offsetPx=start,
              maxFitPx=max(p['errorPx'] for p in pairs.values()),skirtChecks=pairs)
if args.viewer_check:
    points=json.loads(args.viewer_check.read_text('utf8'))
    result['viewerDelta8bit']={color:max(abs(a-b) for p in points if p['color']==color for a,b in zip(p['first'],p['second'])) for color in sorted({p['color'] for p in points})}
    assert len(result['viewerDelta8bit'])==4 and min(result['viewerDelta8bit'].values())>=3
print(result['maxFitPx'])
write('3d/review/check.json',result)
