import json,hashlib,struct
from pathlib import Path
from layout import *
from PIL import Image
import numpy as np
import sys
out=HERE
checks=Path(sys.argv[1])
def load(path):
 raw=path.read_bytes()
 n=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+n]),raw[28+n:]
def d(b):return hashlib.sha256(b).hexdigest()
g,b=load(out/'SOLO60-Ancore.glb')
master,kitdata=load(KIT/'3d/model/ancore-light.glb')
assert b[:len(kitdata)]==kitdata
assert g['materials'][:len(master['materials'])]==master['materials']
assert g['images']==master['images']
byid={n['extras']['id']:n for n in master['nodes'] if 'mesh' in n}
keys={n['extras']['code']:n for n in g['nodes'] if n['name'].startswith('Key.')}
assert len(keys)==64
pts=[[86,142,199,255,312,368,425,482,538,595,651,708,764,849],
 [100,171,227,284,340,397,453,510,566,623,680,736,793,863],
 [107,185,241,298,354,411,467,524,580,637,693,750,842],
 [114,199,255,312,368,425,482,538,595,651,708,764,821,877],
 [93,163,234,446.5,651,708,764,821,877]]
ys=[1625.5,1682,1739,1795,1852]
centres=[];delta=[];bounds=[];codes=[]
for k in grid():
 code=k['code'];n=keys[code];p=n['extras']
 assert p['id']==k['cap'] and p['w']==k['u'] and p['cad']['cadRow']==k['profile']
 mesh=g['meshes'][n['mesh']]
 assert mesh==master['meshes'][byid[k['cap']]['mesh']]
 q=mesh['primitives'][0]
 assert 'metallic-lacquer' in g['materials'][q['material']]['name']
 x,hh,f=np.array(n['translation'])*1000
 x+=W/2
 a=math.cos(TILT);s=math.sin(TILT)
 y=D/2+(f+1.7*s)/a
 r=k['row'];i=len([c for c in codes if c==r]);codes.append(r)
 proj=(57.45+(x-X)*56.55/U,1597.2+(y-Y)*56.55/U)
 err=np.array(proj)-[pts[r][i],ys[r]]
 delta.append(np.abs(err));centres.append([code,*np.round(proj,3)])
 acc=g['accessors'][q['attributes']['POSITION']]
 mi,ma=[np.array(acc[t])*1000 for t in ['min','max']]
 bounds.append((code,x+mi[0],x+ma[0],y+mi[2],y+ma[2]))
assert len(set(n['extras']['id'] for n in keys.values()))==64
gaps=[]
for i,(_,l,r,t,bm) in enumerate(bounds):
 for _,ll,rr,tt,bb in bounds[i+1:]:
  gaps.append(max(ll-r,l-rr,t-bb,tt-bm))
assert min(gaps)>0
proof={'keys':len(keys),'rowCount':[len(a)for a in pts],'maxAxisPx':round(float(np.max(delta)),4),'closestBoundingBoxesMm':round(float(min(gaps)),5),'changedMasterBytes':0,'centresPx':centres,'modelSha':d((out/'SOLO60-Ancore.glb').read_bytes())}
assert proof['maxAxisPx']<=1.5
assert proof['modelSha']==json.loads((checks/'readback.json').read_text())['hashes']['red']
print({k:v for k,v in proof.items()if k!='centresPx'})
dump(checks/'fit.json',proof)
# Median RGB of the red rim in the private reference, rows 334:343, columns 440:1020.
ref=np.array([208.,46.,43.])
for name in ('catalog','left'):
 a=np.array(Image.open(HERE.parent/'preview'/(name+'.png'))).astype(float)
 h,w=a.shape[:2]
 # Centreline, scan for the contiguous red rim.
 med=np.median(a[:,int(w*.36):int(w*.64),:3],axis=1)
 m=np.where((med[:,0]-med[:,1]>63)&(med[:,0]>120))[0]
 print(name,ref,[(int(t.min()),int(t.max()),np.median(med[t],axis=0).round().tolist()) for t in np.split(m,np.where(np.diff(m)>1)[0]+1) if len(t)>2])
