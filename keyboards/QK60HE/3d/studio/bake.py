"""Build the five KeycapPet views directly from the locked D studio and LED profile.
Run capture.py, Measure-Depth.ps1, isolate.py, capture.py --hidden first.
"""
from pathlib import Path
from PIL import Image
import json, numpy as np, sys, shutil
from isolate import layers

here=Path(__file__).resolve().parent
board=here.parents[1]
assembly=board/'3d/builds/stock-frost'
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
def frame(path):
 with Image.open(path) as pic:
  assert pic.size==(1680,944) and pic.mode=='RGBA',path
  return np.array(pic)
def bitmap(path,arr):
 Image.fromarray(arr).save(path,compress_level=6)
def projection(cam):
 m=np.array(cam['clip'])
 return np.array([[840,0,0,840],[0,-472,0,472],[0,0,0,1.]])@m
def plate_field(M,kind,axes,body):
 # Discrete light addresses must not be filtered across neighbouring wells.
 y,x=np.where(kind>=2)
 p=M[:,[0,1,3]].copy()
 p[:,2]+=M[:,2]*1.9
 uv=np.linalg.inv(p)@[x+.5,y+.5,np.ones(len(x))]
 u,v=uv[:2]/uv[2]
 power=np.full(u.shape,np.inf)
 ids=np.zeros(len(x),np.uint8)
 for i,(X,Y,_) in enumerate(axes,1):
  r=((u-X)/6.6)**2+((v-Y-5.14)/5.6)**2
  hit=r<power
  ids[hit]=i
  power[hit]=r[hit]
 # On a foreshortened end face the plate-plane intersection is behind the case.
 # Address the exposed side guides and floor tabs from the nearest case edge.
 for category in [4,5]:
  hit=np.flatnonzero(kind[y,x]==category)
  if not len(hit):continue
  good=np.full(len(hit),np.inf)
  for i,(X,Y,_) in enumerate(axes,1):
   if category==4 and abs(X)<114:continue
   if category==5 and Y<36:continue
   pos=M@[X if category==5 else np.sign(X)*144,Y,1.5 if category==4 else -12,1]
   r=(x[hit]-pos[0]/pos[2])**2+(y[hit]-pos[1]/pos[2])**2
   sel=r<good
   ids[hit[sel]]=i
   good[sel]=r[sel]
  power[hit]=np.minimum(good/1600.,6.)
 scale=np.take([0,0,.67,.84,.25,.27],kind[y,x])
 level=scale*(.16+.49*np.exp(-power*.45)+.35*np.exp(-power*2))
 result=np.zeros((*kind.shape,3),np.uint8)
 result[y,x,0]=ids
 result[y,x,1]=np.rint(255*level*(body[y,x,3]>244))
 assert not np.any(result[kind<2,1])
 return result
def cap_field(M,origin,k,f,travel,x,y,a,view):
 # Fit the single front-facing rectangular diffuser, then the softer
 # return through the PC wall. All lobes are in switch-local millimetres.
 def pixel(p):
  q=M@np.r_[p,1.]
  return q[:2]/q[2]
 X,Y,H=origin
 yy,xx=np.indices(a.shape)
 def lobe(dy,dz,radii,exponent):
  pos=np.array([X,Y+dy,H+dz-f*travel/6])
  center=pixel(pos)
  jac=np.array([pixel(pos+step)-center for step in np.diag(radii)])
  mat=np.linalg.inv(jac.T@jac+np.eye(2)*.55)
  px=xx+x+.5-center[0]
  py=yy+y+.5-center[1]
  if exponent>2:
   # The die has a short horizontal window with rounded ends.
   along=jac[0]/np.linalg.norm(jac[0])
   normal=np.array([-along[1],along[0]])
   width,height=np.sqrt(np.diag(np.array([along,normal])@np.linalg.inv(mat)@np.array([along,normal]).T))
   u=(px*along[0]+py*along[1])/width
   v=(px*normal[0]+py*normal[1])/height
   return np.exp(-.56*(u**4+v**4))
  r=np.maximum(0,mat[0,0]*px**2+2*mat[0,1]*px*py+mat[1,1]*py**2)
  return np.exp(-.5*r**exponent)
 hot=lobe(7.24,8.34,[4.38,1.9,2.37],2.35)
 halo=lobe(7.22,8.24,[5.24,2.90,3.25],1)
 spill=lobe(4.5,10.8,[6.7,5.,4.6],1)
 transmission=1 if k['u']==1 and k['code']!='Escape' else .82
 light=transmission*(.61*hot+.342*halo+.119*spill)
 if view=='rear':light+=.095
 return np.rint(255*np.minimum(1,light)*(a>0)).astype('u1')
def pack(tiles):
 # Stable descending shelf packing, with an unused transparent pixel at (0,0).
 w=3072
 x=y=1
 bottom=1
 for item in sorted(tiles,key=lambda item:-item[0][3]):
  fr=item[0]
  if x+fr[2]+1>w:x,y=1,bottom
  fr[:2]=[x,y]
  bottom=max(bottom,y+fr[3]+1)
  x+=fr[2]+1
 if not tiles:w=bottom=2
 assert w*bottom<=33554432
 atlas=np.zeros((bottom,w,4),'u1')
 led=np.zeros((bottom,w),'u1')
 for (x,y,l,h,_,_),rgb,mask in tiles:
  atlas[y:y+h,x:x+l]=rgb
  led[y:y+h,x:x+l]=mask
 return atlas,led

def build(root,candidate,view,layout):
 folder=root/view
 dest=candidate/'baked'/view
 dest.mkdir(parents=True,exist_ok=True)
 info=read(folder/'camera.json')
 M=projection(info)
 assert info['keys']==[k['code'] for k in layout]
 full=frame(folder/'full0.png')
 body=frame(folder/'plate.png')
 kind=np.fromfile(folder/'static.bin',dtype='u1').reshape(944,1680)
 field=plate_field(M,kind,info['origins'],body)
 # Crop unused transparent margins vertically without changing projection.
 offset=112
 clip=np.s_[offset:offset+720]
 for a in (full,body):
  assert not np.any(a[:offset+4,:,3]) and not np.any(a[offset+716:,:,3])
 order=read(folder/'order.json')
 assert sorted(order)==list(range(61))
 specs=[dict(code=k['code'],frames=[]) for k in layout]
 jobs=read(folder/'groups.json')
 tiles=[]
 for f in range(7):
  src=full if not f else frame(folder/f'full{f}.png')
  isolated={}
  for j in jobs:
   if j['pose']!=f:continue
   secondary=frame(folder/(j['name']+'.png'))
   for n in j['members']:isolated[n-1]=secondary
  for i,(x,y,w,h,a,b) in enumerate(layers(folder,f)):
   frames=specs[i]['frames']
   if not w or not h:
    frames.append([0]*6)
    continue
   assert y>=offset and y+h<=offset+720
   rect=np.s_[y:y+h,x:x+w]
   rgb=src[rect].copy()
   hidden=(a>b)
   if hidden.any():
    sec=isolated[i][rect]
    assert not np.any(sec[hidden,:3].max(axis=1)==0), (view,f,i,'hidden pass not aligned')
    rgb[hidden]=sec[hidden]
   rgb[:,:,3]=a
   rgb[a==0,:3]=0
   light=cap_field(M,info['origins'][i],layout[i],f,info['travel'],x,y,a,view)
   fr=[0,0,w,h,x,y-offset]
   frames.append(fr)
   tiles.append((fr,rgb,light))
 for k in specs:
  if not any(p[2] for p in k['frames']):k['frames']=[]
 atlas,led=pack(tiles)
 desc=dict(version=1,width=1680,height=720,pressTint=[255,185,133,150],keys=[specs[i] for i in order])
 if view=='left':
  assert info['leftView']==read(Path(__file__).resolve().parents[5]/'src/three/left-view.json')
  assert all(abs(info['measured'][k]-info['leftView'][k])<.001 for k in ('azimuth','elevation','roll'))
  desc['leftView']=info['leftView']
 save(dest/'view.json',desc)
 bitmap(dest/'atlas.png',atlas)
 bitmap(dest/'led-atlas.png',led)
 bitmap(dest/'case.png',body[clip])
 bitmap(dest/'led-plate.png',field[clip])
 print(view,'tiles',len(tiles),'atlas',atlas.shape,'moving LED peak',led.max(),flush=True)
if __name__=='__main__':
 root=Path(sys.argv[1])
 dest=root/'qk60he'
 dest.mkdir(exist_ok=True)
 ass=read(board/'assemblies.json')['assemblies'][0]
 assert ass['id']==dest.name and ass['combination']==assembly.name
 layout=read(assembly/'layout.json')
 assert layout['frames']==7
 save(dest/'keyboard.json',dict(formatVersion=1,**{k:ass[k] for k in ('id','name','capabilities')}))
 shutil.copy2(assembly/'layout.json',dest)
 (dest/'baked').mkdir(exist_ok=True)
 lamp=read(assembly/'baked/leds.json')
 lamp['rainbowWhite']=.41
 save(dest/'baked/leds.json',lamp)
 for view in sys.argv[2:] or ass['capabilities']['views']:build(root,dest,view,layout['keys'])
