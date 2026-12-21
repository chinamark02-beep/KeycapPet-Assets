"""Independent GLB readback, dimension report and orthographic shop views."""
from solid import *
from cameras import unit
from PIL import Image
import moderngl as gl
import sys,hashlib
def inspect(out):
 out.mkdir(exist_ok=True,parents=True)
 meshes=[];sha={}
 for c in COLORS:
  file=HERE/'models'/('plato-flower-'+c+'.glb')
  g,b=readglb(file)
  sha[c]=hashlib.sha256(file.read_bytes()).hexdigest()
  meshes.append(hashlib.sha256(b).hexdigest())
 assert meshes[0]==meshes[1]
 def acc(i):
  a=g['accessors'][i];bv=g['bufferViews'][a['bufferView']]
  return np.frombuffer(b,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*(1 if a['type']=='SCALAR' else 3),offset=bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1).astype(float)
 ctx=gl.create_standalone_context(require=330)
 ctx.enable(gl.DEPTH_TEST)
 prog=ctx.program(vertex_shader="""#version 330
 uniform mat4 vp;
 in vec3 p;in vec3 n;in vec3 albedo;
 out vec3 normal;out vec3 base;
 void main(){gl_Position=vp*vec4(p,1);normal=n;base=albedo;}""",fragment_shader="""#version 330
 in vec3 normal;in vec3 base;
 uniform vec3 axis;
 out vec4 data;
 void main(){
 vec3 N=normalize(normal);
 float l=.55+.29*max(dot(N,axis),0.)+.22*dot(N,vec3(-.4,.8,-.3));
 data=vec4(base*l,1.);
 }""")
 grouped={};pieces=[];codes=[]
 for node in g['nodes']:
  name=node['name'];points=[]
  for pr in g['meshes'][node['mesh']]['primitives']:
   v=acc(pr['attributes']['POSITION']);n=acc(pr['attributes']['NORMAL'])
   p=g['materials'][pr['material']]['pbrMetallicRoughness']
   rgb=np.power(p.get('baseColorFactor',[.89,.83,.78])[:3],1/2.2)
   if name.startswith('Key.'):
    mat=np.array([[1,0,0],[0,C,S],[0,-S,C]])
    v=v@mat+np.array(node['translation']);n=n@mat
    codes.append(node['extras']['code'])
   assert np.isfinite(v).all() and abs(np.linalg.norm(n,axis=1)-1).max()<.005
   v*=1000
   points.append(v)
   a=np.c_[v,n,np.broadcast_to(rgb,v.shape)].astype('f4')
   vao=ctx.vertex_array(prog,[(ctx.buffer(a.tobytes()),'3f 3f 3f','p','n','albedo')],ctx.buffer(acc(pr['indices']).astype('u4').tobytes()))
   pieces.append((name,vao))
  grouped[name]=np.vstack(points)
 assert len(codes)==len(set(codes))==84
 v=np.vstack(list(grouped.values()))
 body=grouped['00 / WKL monocoque']
 rotation=np.array([[1.,0,0],[0,C,-S],[0,S,C]])
 local=(body-[0,21.5+D*S/2,0])@rotation
 dims=np.ptp(local,axis=0)
 assert np.max(np.abs(dims-[363,19.9,143]))<.05,dims
 floor=v[:,1].min()
 assert abs(floor)<.001
 ports=np.vstack([q for k,q in grouped.items() if 'USB-C' in k])
 clearance=ports[:,2].min()-body[:,2].min()
 assert clearance>0,clearance
 specs={'hashes':sha,'nodes':len(grouped),'keyCount':len(codes),'localShellMm':dims.round(4).tolist(),'USBInsetTopMm':round(float(clearance),4),'minHeightMm':float(floor)}
 print(specs)
 dump(out/'readback.json',specs)
 views=dict(top=[0,1,0],bottom=[0,-1,0],front=[0,0,1],rear=[0,0,-1],left=[-1,0,0],right=[1,0,0],keybed=[.1,1.,.35])
 for fw in ('front','rear'):
  for side in ('left','right'):
   views[fw+'-'+side]=[(-.8 if side=='left' else .8),(.52 if fw=='front' else -.62),(1 if fw=='front' else -1)]
 for name,d in views.items():
  z=unit(np.array(d,float));x=unit(np.cross([0,0,-1] if name in ('top','bottom') else [0,1,0],z));y=np.cross(z,x)
  orient=np.array([x,y,z]);q=v@orient.T;mid=(q.min(0)+q.max(0))/2
  w,h,length=np.ptp(q,axis=0)+8
  ww,hh=round(w*4),round(h*4)
  f=ctx.simple_framebuffer((ww,hh));f.use();f.clear(.953,.957,.965,1)
  m=np.eye(4);m[:3,:3]=orient;m[:3,3]=-mid;m=np.diag([2/w,2/h,-2/length,1])@m
  prog['vp'].write(m.T.astype('f4').tobytes());prog['axis'].value=tuple(z)
  for obj,vao in pieces:
   if name!='keybed' or not obj.startswith('Key.'):vao.render()
  Image.frombytes('RGB',(ww,hh),f.read(components=3),'raw','RGB',0,-1).save(out/(name+'.png'))
  f.release()
if __name__=='__main__':inspect(Path(sys.argv[1]))
