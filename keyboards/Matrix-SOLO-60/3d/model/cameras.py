"""Same look-at, roll and projected-corner fit as src/three/pet.js."""
from layout import *
import numpy as np,itertools
LEFT=json.loads((LIB.parent/'src/three/left-view.json').read_text('utf-8-sig'))
az=math.radians(LEFT['azimuth'])
DIRS=dict(top=[0,1,0],typing=[0,math.tan(math.radians(56)),1],front=[.42,.75,1.28],
 left=[math.sin(az),math.tan(math.radians(LEFT['elevation'])),math.cos(az)],rear=[.55,-.43,-1.08])
DIRS.update(hero=[-.66,.68,1.23],side=[-1,.12,.115],macro=[-.55,.63,1.])
def unit(x):return x/np.linalg.norm(x)
def camera(name):
 aspect=1680/720
 # Conservative bounds include a margin above the tallest novelty.
 span=np.array([(W+7)/1000,.042,(D+4)/1000])
 corners=(np.array(list(itertools.product((-.5,.5),repeat=3)))*span)
 center=np.array([0,.020,-.0005])
 z=unit(np.array(DIRS[name],float));x=unit(np.cross([0,0,-1] if name=='top' else [0,1,0],z));y=np.cross(z,x)
 if name=='left':
  a=math.radians(LEFT['roll']);x,y=x*math.cos(a)+y*math.sin(a),y*math.cos(a)-x*math.sin(a)
 distance=np.linalg.norm(span)*2.1
 scale=distance/(distance-corners@z) if name!='top' else 1.
 h=1.035*np.max(np.maximum(abs(corners@x)/aspect,abs(corners@y))*scale)
 m=np.eye(4);m[:3,:3]=np.array([x,y,z]).T;m[:3,3]=center+distance*z
 near=distance-.36;far=distance+.36
 pr=np.zeros((4,4))
 if name=='top':
  pr[0,0]=1/(aspect*h);pr[1,1]=1/h;pr[2,2]=-2/(far-near);pr[2,3]=-(far+near)/(far-near);pr[3,3]=1
 else:
  pr[0,0]=distance/(aspect*h);pr[1,1]=distance/h
  pr[2,2]=-(far+near)/(far-near);pr[2,3]=-2*far*near/(far-near);pr[3,2]=-1
 return m,pr@np.linalg.inv(m),h*aspect,distance
