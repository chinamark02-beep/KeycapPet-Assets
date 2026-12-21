"""Vertical sections through the actual mesh along both sides of each outside return."""
import numpy as np,json,base64
from pathlib import Path
p=Path(__file__).resolve().parent
models=json.loads((p/'frame.json').read_text())
def group(tris):
 meshes=[]
 for row in models:
  if row['id'] not in tris: continue
  P=np.frombuffer(base64.b64decode(row['p']),'<f4').astype(float).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
  I=np.frombuffer(base64.b64decode(row['i']),'<u4').reshape(-1,3)
  meshes.append(P[I])
 return np.vstack(meshes)
def cast(mesh,x,y):
 valid=(mesh[:,:,0].min(1)<=x+1e-7)&(mesh[:,:,0].max(1)>=x-1e-7)
 t=mesh[valid]
 a,b,c=t.transpose(1,0,2);u=b-a;v=c-a
 D=u[:,0]*v[:,1]-u[:,1]*v[:,0];D[abs(D)<1e-10]=np.nan
 dx=x-a[:,0,None];dy=y-a[:,1,None]
 h=(dx*v[:,1,None]-dy*v[:,0,None])/D[:,None];k=(dy*u[:,0,None]-dx*u[:,1,None])/D[:,None]
 z=a[:,2,None]+h*u[:,2,None]+k*v[:,2,None]
 return np.where((h>=-1e-7)&(k>=-1e-7)&(h+k<=1.0000001),z,-np.inf).max(0)
report=[]
for end in ['R','L']:
 for label,y0,y1,outer,inner in [
  ('front',-60.2,-50.15,['clevis','lintel'],['Apron_front','Apron_end_'+end]),
  ('back',46.75,58.57,['hood'],['rear_bridge'])]:
  # Compare frame on either side of the joint. The raised tag is not part of either shoulder.
  m1=group(['Side_'+s+'_'+end for s in outer]);m2=group(inner)
  for offset in [.07,.19,.38]:
   x=1 if end=='R' else -1
   y=np.arange(y0,y1,.025)
   a=cast(m1,x*(144.10+offset),y);b=cast(m2,x*(144.10-offset),y)
   valid=np.isfinite(a)&np.isfinite(b)
   d=abs(a[valid]-b[valid]);k=np.argmax(d)
   loc=y[valid][k]
   report.append(dict(end=end,side=label,offset=offset,n=len(y),missed=int(len(y)-len(d)),peak=round(d[k],5),where=round(loc,3),sideZ=round(a[valid][k],4),crossZ=round(b[valid][k],4),median=round(np.median(d),5)))
   print(end,label,offset,len(d),len(y),round(d[k],3),round(loc,3),round(a[valid][k],2),round(b[valid][k],2))
(p/'seams.json').write_text(json.dumps(report,indent=1))