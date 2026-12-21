"""Fit the shared OEM projection. Input pixels are read from the original files;
the workstation upright frame is a change of coordinates for measurement only.
"""
from pathlib import Path
from itertools import chain
import json,sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from PIL import Image
here=Path(__file__).resolve().parent
wd=Path(sys.argv[1]);src=here.parents[1]/'originals'
# Four top-edge intersections including inferred continuations through radii.
# Fit the main cut-out, F-row crown centres; hold out the mode pad and nav keys.
fit=np.array([
 [0,0,0,90,18], [323.35,0,0,970,4], [0,-143.42,0,6,404], [323.35,-143.42,0,903,401],
 [18.8,-21.37,8.45,119,62], [304.55,-21.37,8.45,901,50], [37.85,-46.8,8.45,158,131],
 [21.18,-124.9,6.65,67,338], [304.55,-124.9,6.65,849,336],
 [285.22,-22.17,-.22,855,66], [36.65,-22.17,-.22,177,76],
 [140.24,-124.9,7.5,398,337], [47.38,-66,6.3,171,181]])
hold=np.array([[304.43,-104.69,.56,862,294],[304.55,-66,6.3,876,175],[271.21,-21.37,8.45,807,52],[52.14,-86.5,5.95,176,232],[285.5,-105.8,6.65,807,283]])
center=np.array([161.675,-71.71,0.])
def project(p,xyz):
 R=Rotation.from_rotvec(p[:3]).as_matrix()
 local=(xyz-center)@R
 return local[:,:2]*[1,-1]*p[3]/(1-local[:,2:3]/p[4])+p[5:]
def residual(p):
 return (project(p,fit[:,:3])-fit[:,3:]).ravel()
# Orthographic limit allowed for a far vantage.
R=Rotation.from_euler('xy',[-.45,.43]).as_rotvec()
res=least_squares(residual,[*R,3.,3000,485,210],x_scale='jac',bounds=([-1,-1,-1,2,900,430,110],[1,1,1,4,300000,560,280]))
p=res.x
M=Rotation.from_rotvec(p[:3]).as_matrix()
cam=np.eye(4)
cam[:3,:3]=M
cam[:3,3]=M[:,2]*p[4]+center
f=p[3]*p[4];width,height=990,421
rec={'width':width,'height':height,'world':list(cam.T.ravel()),'focalPx':f,'cx':p[5],'cy':p[6],
 'fit':fit.tolist(),'heldOut':hold.tolist(),'fitPx':res.fun.reshape(-1,2).round(2).tolist(),
 'heldPx':(project(p,hold[:,:3])-hold[:,3:]).round(2).tolist()}
print(json.dumps(rec,indent=2)[:500],rec['fitPx'],rec['heldPx'])
(wd/'register.json').write_text(json.dumps(rec,indent=2))
