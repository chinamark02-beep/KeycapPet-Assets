from pathlib import Path
import numpy as np
import json
from PIL import Image
w=Path(__file__).resolve().parent
p=w.parents[1]
photo=p/'originals/owner/assembled.jpg'
if not photo.is_file():
 raise SystemExit('Re-measurement needs a local reference photo. See case-inspection.json for the saved measurements.')
a=np.asarray(Image.open(photo)).astype(float)
red=(a[:,:,0]>85)&(a[:,:,1]<a[:,:,0]*.43)&(a[:,:,2]<a[:,:,0]*.52)
tl=np.where(red[460:540,190:1570].any(0))[0]+190
bt=np.where(red[955:1037,180:1590].any(0))[0]+180
ls=np.arange(550,955,2)
t=np.polyfit(tl,460+red[460:540,tl].argmax(0),1)
b=np.polyfit(bt,1036-red[955:1037,bt][::-1].argmax(0),1)
l=np.polyfit(ls,40+red[ls,40:225].argmax(1),1)
r=np.polyfit(ls,1697-red[ls,1480:1698][:,::-1].argmax(1),1)
def corner(T,L):
 tx,ty=T;lx,ly=L
 x=(ty*lx+ly)/(1-tx*lx);return float(x),float(tx*x+ty)
corners=[corner(t,l),corner(t,r),corner(b,r),corner(b,l)]
A=[]
for (x,y),(u,v) in zip([(0,0),(1,0),(1,1),(0,1)],corners):
 A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]
H=np.r_[np.linalg.solve(A,np.array(corners).flatten()),1].reshape((3,3))
def probe(x):
 start=int(np.polyval(b,x))-62
 y=start+int(red[start:start+63,x].argmax())
 q,u,v=np.linalg.inv(H)@[x,y,1.]
 u/=v
 depth=(5*19.05/2+.47+.19-4*19.05/84)/(u-.5)
 def residual(mm,lip):
  z=.5+(5*19.05/2+lip-4*19.05/84)/mm
  X=(H[0,2]+H[0,1]*z-x*(H[2,1]*z+1))/(x*H[2,0]-H[0,0])
  u0,v0,c=H@[X,z,1]
  return round(v0/c-y,3)
 return {'x':x,'observedY':int(y),'estimateMm':round(depth,3),'oldPx':residual(466*19.05/84,.55),'newPx':residual(110.85,.66)}
result={'frame':corners,'matrix':H.tolist(),'candidateDepth':110.85,'fit':[probe(x) for x in [181,260,460,617,899,1049,1408,1506]],'probe':[probe(x) for x in [207,317,560,696,776,946,1062,1110,1146,1464,1512,1586]]}
result['oldPx']=np.mean([abs(i['oldPx']) for i in result['probe']])
result['newPx']=np.mean([abs(i['newPx']) for i in result['probe']])
print(json.dumps(result,indent=2))
print('Across 12 additional probes, residual:',result['oldPx'],result['newPx'])
