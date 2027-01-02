"""Polygonal milling, glTF assembly. Millimetres in drawings, metres in GLB."""
import struct,json,math
from collections import defaultdict
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,box,Point
from shapely.geometry.polygon import orient
import mapbox_earcut as cut
from layout import *
C,S=math.cos(TILT),math.sin(TILT)
def rr(x,y,w,d,r,segments=14):
 r=min(r,w*.5-1.e-4,d*.5-1.e-4)
 return box(x+r,y+r,x+w-r,y+d-r).buffer(r,quad_segs=segments) if r>0 else box(x,y,x+w,y+d)
def circle(x,y,r):return Point(x,y).buffer(r,quad_segs=18)
def pieces(p):
 if p.is_empty:return
 if p.geom_type=='Polygon':
  if p.area>1e-7:yield orient(p,1)
 else:
  for k in getattr(p,'geoms',[]):yield from pieces(k)
def loops(poly):return [np.array(r.coords)[:-1,:2] for r in [poly.exterior,*poly.interiors]]
def pose(v,frame):
 x,y,z=np.moveaxis(v,-1,0)
 if frame=='base':r=[W/2-x,1.7-z,y-D/2]
 elif frame=='port':r=[x-W/2,21.5+D*S-y*C-z*S,-D/2*C-y*S-z*C]
 else:r=[x-W/2,21.5+(D-y)*S+z*C,(y-D/2)*C+z*S]
 return np.stack(r,axis=-1)/1000
def xyz(a,z):
 h=z(a[:,1]) if callable(z) else np.full(len(a),z)
 return np.column_stack([a,h])
def readglb(path):
 raw=path.read_bytes()
 size=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+size]),bytearray(raw[28+size:])
def writeglb(path,g,b):
 while len(b)%4:b.append(0)
 g['buffers']=[{'byteLength':len(b)}]
 a=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
 a+=b' '*(-len(a)%4)
 path.parent.mkdir(exist_ok=True,parents=True)
 path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(a)+len(b),len(a),0x4e4f534a)+a+struct.pack('<I4s',len(b),b'BIN\0')+b)
def lin(col):return [((int(col[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]
class Model:
 def __init__(self):
  self.g,self.bin=readglb(HOSE/'3d/model/monster-rubber-hose.glb')
  self.nodes={o['name']:o for o in self.g['nodes'] if 'mesh' in o}
  self.g['nodes']=[];self.g['scenes']=[{'name':'Matrix PLATO • Chapter 2 S2 / WKL','nodes':[]}];self.g['scene']=0
  self.g['asset']['generator']='KeycapPet | PLATO Chapter 2 • Flower / WKL'
  self.data=defaultdict(lambda:defaultdict(list));self.mats={};self.frame='deck'
 def mat(self,name,hex,metal=0,rough=.55):
  self.mats[name]=len(self.g['materials'])
  self.g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=lin(hex)+[1.],metallicFactor=metal,roughnessFactor=rough)))
  return name
 def add(self,name,mat,v):
  self.data[name][mat].append(pose(np.asarray(v)[:,::-1] if self.frame=='port' else np.asarray(v),self.frame))
 def face(self,name,mat,p,z,up=True):
  for poly in pieces(p):
   ls=loops(poly);a=np.vstack(ls)
   t=cut.triangulate_float64(a,np.cumsum([len(i)for i in ls],dtype=np.uint32)).reshape(-1,3)
   if up:t=t[:,::-1]
   self.add(name,mat,xyz(a,z)[t])
 def wall(self,name,mat,p,z0,z1):
  for poly in pieces(p):
   for ring in loops(poly):
    a=xyz(ring,z0);b=xyz(ring,z1)
    self.connect(name,mat,a,b)
 def connect(self,name,mat,a,b,port=None):
  if len(a)!=len(b):raise ValueError(name)
  an=np.roll(a,-1,axis=0);bn=np.roll(b,-1,axis=0)
  keep=np.ones(len(a),dtype=bool)
  if port is not None and -a[0,2]>port.bounds[1] and -b[0,2]<port.bounds[3]:
   # Intersect each strip of the bowed rear wall with a common port outline.
   i,=np.flatnonzero((a[:,1]<2)&(an[:,0]-a[:,0]>300))
   keep[i]=False
   start,end=-b[i,2],-a[i,2]
   hole=box(a[i,0],start,an[i,0],end)-port
   z=lambda y:-np.interp(y,[start,end],[b[i,1],a[i,1]])
   self.frame='port'
   self.face(name,mat,hole,z)
   for line in sh.get_parts(port.exterior.intersection(box(0,start,W,end))):
    if line.geom_type!='LineString':continue
    q=np.array(line.coords)
    k=xyz(q,z);j=xyz(q,-2.55)
    for tri in (np.stack([k[:-1],k[1:],j[1:]],1),np.stack([k[:-1],j[1:],j[:-1]],1)):
     self.add(name,mat,tri[:,::-1])
   self.frame='deck'
  self.add(name,mat,np.stack([a,b,bn],1)[keep])
  self.add(name,mat,np.stack([a,bn,an],1)[keep])
 def rounded_skin(self,profiles):
  """Interpolate only the outer swept wall. The USB cut, wells and underside retain hard edges."""
  layers=[]
  for shape,z in profiles:
   ring=loops(orient(shape,1))[0]
   ring=np.roll(ring,-np.argmin(ring[:,0]+ring[:,1]*.522),axis=0)
   layers.append(xyz(ring,z))
  q=np.stack(layers)
  # A straight run and its adjoining arc have one common, exact tangent.
  r=8.1-q[:,:,0].min(1)[:,None,None]
  radial=q[:,:,:2]-np.clip(q[:,:,:2],q[:,:,:2].min(1,keepdims=True)+r,q[:,:,:2].max(1,keepdims=True)-r)
  tangent=np.stack((-radial[:,:,1],radial[:,:,0],np.zeros_like(q[:,:,2])),axis=-1)
  delta=np.diff(q,axis=0)
  delta/=np.linalg.norm(delta,axis=2,keepdims=True)
  slope=np.concatenate((delta[:1],delta[:-1]+delta[1:],delta[-1:]))
  n=np.cross(tangent,slope)
  n/=np.linalg.norm(n,axis=2,keepdims=True)
  n[-1]=(0,0,1)
  n=(pose(n,'deck')-pose(np.zeros(3),'deck'))*1000
  self.shell_normals={tuple(v):u for v,u in zip(pose(q,'deck').reshape(-1,3).round(10),n.reshape(-1,3))}
 def loft(self,name,mat,profiles,inside=False,port=None):
  last=None
  for shape,z in profiles:
   ring=loops(orient(shape,1))[0]
   ring=np.roll(ring,-np.argmin(ring[:,0]+ring[:,1]*.522),axis=0)
   a=xyz(ring,z)
   if inside:a=a[::-1]
   if last is not None:self.connect(name,mat,last,a,port)
   last=a
 def extrude(self,name,mat,p,z0,z1,closed=True):
  self.face(name,mat,p,z1)
  self.wall(name,mat,p,z0,z1)
  if closed:self.face(name,mat,p,z0,False)
 def rounded(self,name,mat,x,y,w,d,rad,z0,z1,edge):
  edge=min((z1-z0)*.46,rad*.8,edge)
  layers=[]
  for deg in range(-90,1,18):
   t=math.radians(deg);i=edge*(1-math.cos(t))
   layers.append((rr(x+i,y+i,w-2*i,d-2*i,rad-i),z0+edge*(1+math.sin(t))))
  layers+= [(shape,z0+z1-z)for shape,z in reversed(layers)]
  self.loft(name,mat,layers)
  self.face(name,mat,layers[0][0],z0,False);self.face(name,mat,layers[-1][0],z1)
 def key(self,k):
  n=self.nodes[k['cap']].copy();n['name']='Key.'+k['code']
  n['translation']=pose(np.array([k['x'],k['y'],-2.3]),'deck').tolist()
  n['rotation']=[math.sin(TILT/2),0,0,math.cos(TILT/2)]
  n['extras']={**n['extras'],'role':'key','code':k['code'],'travelMm':3.6}
  self.node(n)
 def node(self,n):
  self.g['scenes'][0]['nodes'].append(len(self.g['nodes']));self.g['nodes'].append(n)
 def accessor(self,v,typ):
  a=np.ascontiguousarray(v,dtype='<u4' if typ=='SCALAR' else '<f4')
  while len(self.bin)%4:self.bin.append(0)
  self.g['bufferViews'].append(dict(buffer=0,byteOffset=len(self.bin),byteLength=a.nbytes,target=34963 if typ=='SCALAR'else 34962))
  self.bin+=a.tobytes()
  info=dict(bufferView=len(self.g['bufferViews'])-1,componentType=5125 if typ=='SCALAR' else 5126,count=len(a),type=typ)
  if typ=='VEC3':info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  self.g['accessors'].append(info)
  return len(self.g['accessors'])-1
 def finish(self):
  for name,mats in self.data.items():
   prim=[]
   for mat,arrays in mats.items():
    tris=np.concatenate(arrays)
    norm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    length=np.linalg.norm(norm,axis=1)
    keep=length>1e-15
    n=(norm[keep]/length[keep,None]).repeat(3,axis=0)
    pts=tris[keep].reshape(-1,3)
    if not len(pts):continue
    if name=='00 / WKL monocoque' and mat in ('Ceramic coat','CNC return'):
     # Restrict smoothing to the outside. A drilled face can share a point
     # with the outside, but never the same normal at a sharp intersection.
     for i,v in enumerate(pts.round(10)):
      u=self.shell_normals.get(tuple(v))
      if u is not None and np.dot(n[i],u)>.87:n[i]=u
    # Share coplanar vertices but preserve breaks at machined edges.
    raw=np.round(np.column_stack([pts,n]),8)
    vs,idx=np.unique(raw,axis=0,return_inverse=True)
    prim.append(dict(material=self.mats[mat],attributes=dict(POSITION=self.accessor(vs[:,:3],'VEC3'),NORMAL=self.accessor(vs[:,3:],'VEC3')),indices=self.accessor(idx.ravel(),'SCALAR')))
   if not prim:continue
   self.node(dict(name=name,mesh=len(self.g['meshes']),extras={'role':'fixed'}))
   self.g['meshes'].append(dict(name=name,primitives=prim))
  old=self.g['meshes']; self.g['meshes']=[]
  for o in self.g['nodes']:
   self.g['meshes'].append(old[o['mesh']]);o['mesh']=len(self.g['meshes'])-1
  for color,(zh,hex) in COLORS.items():
   for mat in ['Ceramic coat','CNC return','Lower case','UV ink','Contact shadow']:
    p=self.g['materials'][self.mats[mat]]['pbrMetallicRoughness']
    rgb=np.array(lin(hex))
    if mat=='UV ink':rgb=np.array(lin('FFF2C1' if color=='sunflower' else 'ECF6FF'))
    rgb*=dict(zip(['Ceramic coat','CNC return','Lower case','UV ink','Contact shadow'],[1.,1.045,.93,1.,.34]))[mat]
    p['baseColorFactor']=np.clip(rgb,0,1).tolist()+[1.]
   writeglb(HERE/'models'/('plato-flower-'+color+'.glb'),self.g,self.bin)
