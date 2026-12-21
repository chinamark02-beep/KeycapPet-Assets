"""Estimate a perspective review camera from visible rim lines. No paint or warp."""
import numpy as np, json
from pathlib import Path
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
here=Path(__file__).resolve().parent
# Pixel lines of inner step, source star.jpg (3000x3000). Exclude corner radii.
def cross(left,rear):
 p,u= (54.,.234) if left else (1706.,.376)
 q,v= (1627.,-.493) if rear else (2270.,-.481)
 x=(p+u*q)/(1-u*v)
 return [x,q+v*x]
data=np.array([cross(l,h) for h in (True,False) for l in (True,False)])
points=np.array([[x,-y,0.28] for y in (2.,141.42) for x in (2.,321.35)])
origin=np.array([161.675,-71.71,-11])
def compute(P,pts):
 f=np.exp(P[-1])
 rot=R.from_rotvec(P[:3]).as_matrix()
 q=(pts-origin)@rot+P[3:6]
 return q[:,:2]/(-q[:,2:])*[f,-f]+[1500,1500]
def cost(P):
 return (compute(P,points)-data).ravel()
start=[*R.from_euler('XZ',[.57,-.44]).as_rotvec(),-42,18,-1900,np.log(11200)]
fit=least_squares(cost,start,xtol=1.e-13,ftol=1.e-13,bounds=([-3]*3+[-500,-500,-6000,np.log(2400)],[3]*3+[500,500,-400,np.log(40000)]))
p=fit.x
ref=[[38.13,-22.17,-.22],[285.22,-22.17,-.22],[304.43,-104.69,.2]]
holdout=[[579,1432],[1807,828],[2026,1119]]
actual=compute(p,np.array(ref))
err=np.linalg.norm(actual-np.array(holdout),axis=1)
mat=np.eye(4)
mat[:3,:3]=R.from_rotvec(p[:3]).as_matrix()
mat[:3,3]=origin-mat[:3,:3]@p[3:6]
# Crop x 231..2331 and y 531..2181 with original centre 1500,1500
w,h=2100,1650
f=np.exp(p[-1])
proj=[2*f/w,0,0,0,0,2*f/h,0,0,2*(1281-1500)/w,2*(1500-1356)/h,-1,-1,0,0,-4,0]
result={'w':w,'h':h,'world':mat.T.ravel().tolist(),'proj':proj,'ortho':False}
metrics=dict(idealCorners=data.tolist(),reprojection=compute(p,points).tolist(),rimRmsPixels=float(np.sqrt((fit.fun**2).mean())),holdoutRef=holdout,holdoutReprojection=actual.tolist(),errorsPixels=err.tolist(),maxHoldoutPixels=float(max(err)),focalPixels=f)
print(metrics)
(here/'review/overlook.json').write_text(json.dumps(result))
(here/'review/registration.json').write_text(json.dumps(metrics,indent=2))
