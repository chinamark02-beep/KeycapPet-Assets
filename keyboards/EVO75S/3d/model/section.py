"""Cross the actual display mesh through the centre, retaining the outermost silhouette."""
from pathlib import Path
import base64, json
import numpy as np
here=Path(__file__).resolve().parent
data=json.loads((here/'body.json').read_text('utf8'))
def edges(d):
 a=np.frombuffer(base64.b64decode(d['p']),'<f4').astype(float).reshape(-1,3)
 t=np.frombuffer(base64.b64decode(d['i']),'<u4').reshape(-1,3)
 e=a[np.stack([t,np.roll(t,1,axis=1)],axis=-1)].reshape(-1,2,3)
 return e
def sliceAt(e,i,x):
 q=e[((e[:,0,i]<=x)&(e[:,1,i]>x))|((e[:,0,i]>x)&(e[:,1,i]<=x))]
 a=q[:,0];b=q[:,1];s=(x-a[:,i])/(b[:,i]-a[:,i])
 return a+(b-a)*s[:,None]
e=edges(next(d for d in data if d['name']=='05.waist'))
tri=e.reshape(-1,3,2,3)
cross=tri[(tri[:,:,:,0].min(axis=(1,2))<160)&(tri[:,:,:,0].max(axis=(1,2))>160)]
e=sliceAt(cross.reshape(-1,2,3),0,160).reshape(-1,2,3)
def depth(z):
 p=sliceAt(e,2,z)
 return round(-p[:,1].max(),4)
samples=[[round(z,2),depth(z)] for z in np.arange(-18.81,-33.85,-.05)]
print(samples[::20],samples[-1],min(np.diff(np.array(samples)[:,1])))
assert min(np.diff(np.array(samples)[:,1]))>=-.0002
(here.parent/'review/profile.json').write_text(json.dumps(samples))