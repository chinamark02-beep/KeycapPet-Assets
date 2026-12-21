"""Fit the sloping web to trace and side elevations on the calibrated switch plane."""
from pathlib import Path
import json,cv2,numpy as np,math
base=Path('work/qk-c')
info=json.loads((base/'source.json').read_text(encoding='utf8'))
cams=json.loads((Path(__file__).parent/'survey/cameras.json').read_text())
def rect(camera):
 c=cams[camera]
 d,up,o=map(lambda k:np.array(c[k]),('direction','up','position'))
 f=c['height']/2/np.tan(np.radians(c['fov']/2))
 mult=np.array([np.cross(up,d)*f-500*d,-up*f-375*d,-d])
 mat=mult@np.column_stack((np.array([0,0,1]),np.array([0,1,0]),np.array([-146.5,0,0])-o))
 r=info['left']
 q=(np.array(r['padding'])-np.array(r['crop'][:2]))
 if camera=='side-lit':q=[0,0]
 raw=np.array([[4.096,0,q[0]],[0,4.096,q[1]],[0,0,1]])@mat
 return raw
def segments(k,layer):
 im=cv2.imread(str(base/('refs' if layer=='lit' else layer)/(k+('.jpg' if layer=='ink' else '.png'))),0)
 scale=np.float64(info[k]['shape'])/np.float64(im.shape[::-1])
 if layer=='lit':
  im=cv2.imread(str(Path(__file__).parent/'../../originals/owner/side-lit.jpg'),0);scale=[1.,1.]
 mat=np.linalg.inv(rect('side-lit' if layer=='lit' else 'side-left'))@np.diag([*scale,1])
 l=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD).detect(im)[0].reshape(-1,2,2)
 p=cv2.perspectiveTransform(l,mat)
 p=p[np.linalg.norm(p[:,1]-p[:,0],axis=1)>3]
 p=p[np.argsort(p[:,:,0].mean(axis=1))]
 return p

def candidates(layer):
 lines=[[],[]]
 for a,b in segments('left',layer):
  if b[0]<a[0]:a,b=b,a
  if (b-a)[0]<3.4: continue
  slope=(b-a)[1]/(b-a)[0]
  if not .54<slope<.70 or min(a[1],b[1])<-13.5 or max(a[1],b[1])>-3: continue
  mid=a[0]+(-8-a[1])/slope
  for j,center in enumerate((6.3,20.3)):
   if abs(mid-center)<2:lines[j].append([*a,*b,slope,mid])
 return lines
obs={k:candidates(k) for k in ('lit','ink','refs')}
for i in range(2):
 assert obs['ink'][i] and (obs['lit'][i] or obs['refs'][i])
# Independent edge locations, common draft. Macro has a long straight portion
# in the rear cut. Use centreline of the two ink edges to refine direction.
p=np.array([l[4] for pair in obs['ink'] for l in pair])
r=np.array([l[4] for mode in ['lit','refs'] for pair in obs[mode] for l in pair])
slope=round(float(.45*np.median(p)+.55*np.median(r)),5)
def rail(i):
 primary=np.median([l[5] for mode in ['lit','refs'] for l in obs[mode][i]])
 ink=np.median([l[5] for l in obs['ink'][i]])
 return round(float(.80*primary+.20*ink),4)
report=dict(observed=obs,grad=slope,angle=round(math.degrees(math.atan(slope)),3),crossingsYminus8=[rail(0),rail(1)])
print(report['angle'],report['crossingsYminus8'])
Path(__file__).with_name('rail-lines.json').write_text(json.dumps(report,indent=2,default=float))
