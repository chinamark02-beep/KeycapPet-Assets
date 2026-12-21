"""Rasterise the 84 CAD caps at each physical stop, using the same Cycles camera.
Usage: python bake.py <cycles-case-dir> [top typing ...]. Requires ModernGL 5.
"""
from solid import *
from cameras import *
from PIL import Image
import moderngl as gl
import io,time,sys,shutil,os
WIDTH,HEIGHT=1680,720
SS=int(os.environ.get('PLATO_SS','3'))
SIDE=2048
TRAVEL=np.array([0,-C,-S])*.0036
VERT="""#version 330
uniform mat4 vp;
uniform vec3 lift;
in vec3 p;
in vec3 n;
in vec2 uv;
out vec3 normal;
out vec3 pos;
out vec2 st;
void main(){
  pos=p+lift;
  gl_Position=vp*vec4(pos,1.);
  normal=n;st=uv;
}"""
DEPTH="""#version 330
out float depth;
void main(){depth=gl_FragCoord.z;}"""
FRAG="""#version 330
uniform sampler2D pigment;
uniform sampler2D shell;
uniform sampler2DArray maps;
uniform mat4 lights[12];
uniform vec3 dirs[12];
uniform vec3 eye;
in vec3 normal;
in vec3 pos;
in vec2 st;
out vec4 color;
float hit(int i, vec3 n){
  vec3 q=(lights[i]*vec4(pos+n*.00031,1.)).xyz*.5+.5;
  float v=0.;
  for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){
    float d=texture(maps,vec3(q.xy+vec2(a,b)*.00042,float(i))).r;
    v+=smoothstep(-.00092,.00092,d-q.z+.00036);
  }
  return v/9.;
}
void main(){
 if(gl_FragCoord.z>texelFetch(shell,ivec2(gl_FragCoord.xy),0).r+.000001)discard;
 vec3 base=pow(texture(pigment,st).rgb,vec3(2.2));
 vec3 v=normalize(eye-pos);
 vec3 n=normalize(normal);
 float h=dot(pos-vec3(0.,.028974,-.000392),vec3(0.,.994522,.104528))*1000.;
 float cavity=smoothstep(-4.5,4.6,h);
 float upward=max(0.,dot(n,vec3(0.,.99452,.10453)));
 vec3 light=vec3(.197,.19,.193)+vec3(.148,.137,.145)*upward;
 float spec=0.;
 for (int i=0;i<12;i++){
  vec3 l=dirs[i];
  float incidence=max(0.,dot(n,l));
  if(incidence<=0.)continue;
  float mask=hit(i,n);
  vec3 silk=i<6?vec3(1.,.976,.944):(i<9?vec3(.91,.951,1.):vec3(1.,.97,.948));
  float energy=i<6?.080:(i<9?.071:.086);
  vec3 bisector=normalize(l+v);
  float shine=pow(max(0.,dot(n,bisector)),18.);
  light+=energy*silk*incidence*mix(.15,1.,mask);
  spec+=energy*mask*shine;
 }
 float fres=pow(1.-clamp(dot(n,v),0.,1.),3.);
 float fall=1.-1.76*pow(pos.x+.024,2.)-.59*pos.z;
 float dither=fract(sin(dot(floor(gl_FragCoord.xy),vec2(18.43,72.13)))*4112.79)-.5;
 vec3 col=(base*light*fall+vec3(.048*spec+.019*fres+.0018))*mix(.57,1.,cavity);
 col*=1.+dither*.033;
 color=vec4(pow(max(vec3(.0001),col),vec3(1./2.2)),1.);
}"""
def mat(m):return np.ascontiguousarray(m.T,dtype='f4').tobytes()
def texrgb(c):
 return tuple(int(round(255*x**(1/2.2))) for x in c[:3])
class Raster:
 def __init__(self):
  self.ctx=ctx=gl.create_standalone_context(require=330)
  print('renderer',ctx.info['GL_RENDERER'],SS,flush=True)
  ctx.enable(gl.DEPTH_TEST)
  self.shader=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
  self.zpass=ctx.program(vertex_shader=VERT,fragment_shader=DEPTH)
  size=(WIDTH*SS,HEIGHT*SS)
  self.base=ctx.depth_texture(size);self.base.compare_func=''
  self.cavity=ctx.framebuffer([ctx.renderbuffer(size,1,dtype='f4')],self.base)
  self.fb=ctx.framebuffer([ctx.renderbuffer(size,4)],ctx.depth_renderbuffer(size))
  self.keys=[];self.fixed=[];self.all=[]
  g,b=readglb(HERE/'models/plato-flower-sunflower.glb')
  def chunk(i):
   v=g['bufferViews'][i];s=v.get('byteOffset',0)
   return b[s:s+v['byteLength']]
  def acc(i):
   a=g['accessors'][i]
   return np.frombuffer(chunk(a['bufferView']),dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
  for node in g['nodes']:
   code=node.get('extras',{}).get('code')
   for pr in g['meshes'][node['mesh']]['primitives']:
    attrs=pr['attributes'];v=acc(attrs['POSITION'])
    ix=ctx.buffer(np.ascontiguousarray(acc(pr['indices']),dtype='u4').tobytes())
    if code:
     rot=np.array([[1,0,0],[0,C,S],[0,-S,C]])
     v=v@rot+np.array(node['translation'])
     n=acc(attrs['NORMAL'])@rot
     uv=acc(attrs['TEXCOORD_0'])
     pbr=g['materials'][pr['material']]['pbrMetallicRoughness']
     if 'baseColorTexture' in pbr:
      source=g['textures'][pbr['baseColorTexture']['index']]['source']
      im=Image.open(io.BytesIO(chunk(g['images'][source]['bufferView']))).convert('RGB')
     else:im=Image.new('RGB',(4,4),texrgb(pbr['baseColorFactor']))
     tex=ctx.texture(im.size,3,im.tobytes());tex.build_mipmaps()
     tex.repeat_x=tex.repeat_y=False;tex.anisotropy=4
     verts=ctx.buffer(np.ascontiguousarray(np.c_[v,n,uv],dtype='f4').tobytes())
     vao=ctx.vertex_array(self.shader,[(verts,'3f 3f 2f','p','n','uv')],ix)
     self.keys.append((code,v,vao,tex))
    pos=ctx.buffer(np.ascontiguousarray(v,dtype='f4').tobytes())
    z=ctx.vertex_array(self.zpass,[(pos,'3f','p')],ix)
    self.all.append(z)
    if not code:self.fixed.append(z)
  assert len(self.keys)==84
  self.zpass['lift'].value=(0,0,0)
  self.lightmaps()
 def lightmaps(self):
  ctx=self.ctx
  dirs=[(-.75,1,-.55),(-.22,1,-.54),(-.83,1,.14),(-.34,1,.12),(-.68,1,-.22),(-.07,1,-.07),
        (.48,1,.72),(1.,.72,.57),(.65,.89,.18),(.04,.49,-1),(.65,.76,-1),(-.65,.59,-1)]
  f=ctx.framebuffer([ctx.renderbuffer((SIDE,SIDE),1,dtype='f4')],ctx.depth_renderbuffer((SIDE,SIDE)))
  f.use();mats=[];vectors=[]
  self.maps=ctx.texture_array((SIDE,SIDE,len(dirs)),1,dtype='f4')
  for i,direction in enumerate(dirs):
   z=unit(np.array(direction));x=unit(np.cross([0,0,-1],z));y=np.cross(z,x)
   m=np.eye(4);m[:3,:3]=np.array([x,y,-z])/.226;m[:3,3]=-m[:3,:3]@np.array([0,.021,0])
   mats.append(mat(m));vectors.append(z)
   f.clear(1.,1.,1.,1.);self.zpass['vp'].write(mat(m))
   for vao in self.all:vao.render()
   self.maps.write(f.read(components=1,dtype='f4'),viewport=(0,0,i,SIDE,SIDE,1))
  f.release()
  s=self.shader
  s['lights'].write(b''.join(mats));s['dirs'].write(np.asarray(vectors,dtype='f4').tobytes())
  s['pigment'].value=0;s['shell'].value=1;s['maps'].value=2
 def view(self,name):
  ctx=self.ctx;cam,vp,_,_=camera(name)
  self.cavity.use();self.cavity.clear()
  self.zpass['vp'].write(mat(vp))
  for vao in self.fixed:vao.render()
  self.fb.use();self.fb.clear()
  self.base.use(1);self.maps.use(2)
  shdr=self.shader;shdr['vp'].write(mat(vp));shdr['eye'].value=tuple(cam[:3,3])
  def bounds(v):
   pts=np.vstack((v,v+TRAVEL))
   t=pts@vp[:,:3].T+vp[:,3]
   xy=(t[:,:2]/t[:,3:]+1)*[WIDTH/2,HEIGHT/2]
   x,y=np.maximum(0,np.floor(xy.min(0)).astype(int)-2)
   r,b=np.minimum([WIDTH,HEIGHT],np.ceil(xy.max(0)).astype(int)+2)
   return int(x),int(y),int(r-x),int(b-y)
  def depth(item):
   v=item[1]
   return (v.min(0)+v.max(0))@cam[:3,2]/2
  records=[];pieces=[];occlusion=[]
  for code,v,vao,tex in sorted(self.keys,key=depth):
   x,y,w,h=bounds(v);vpix=x*SS,y*SS,w*SS,h*SS
   tex.use(0);frames=[]
   records.append(dict(code=code,frames=frames))
   for i in range(7):
    self.fb.clear(viewport=vpix);ctx.scissor=vpix
    shdr['lift'].value=tuple(TRAVEL*i/6)
    vao.render();ctx.scissor=None
    raw=self.fb.read(viewport=vpix,components=4,alignment=1)
    im=Image.frombytes('RGBA',vpix[2:],raw,'raw','RGBA',0,-1)
    rect=im.getbbox()
    if not rect:
     if i==0:break
     frames.append([0,0,0,0,0,0]);continue
    if not i:
     z=self.fb.read(viewport=vpix,attachment=-1,components=1,dtype='f4')
     occlusion.append((code,x*SS,y*SS,np.frombuffer(z,dtype='f4').reshape(h*SS,w*SS)))
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    bb=im.getchannel('A').point(lambda a:255 if a>5 else 0).getbbox()
    if not bb:raise ValueError((name,code,i))
    im=im.crop(bb)
    frame=[0,0,im.width,im.height,x+bb[0],HEIGHT-y-h+bb[1]]
    frames.append(frame);pieces.append((im,frame))
  records=sort_overlaps(records,occlusion)
  # First-fit decreasing height, with gutters around each crop.
  rows=[];at=1
  for im,f in sorted(pieces,key=lambda a:-a[0].height):
   row=next((row for row in rows if row[0]+im.width+1<=2048),None)
   if row is None:row=[1,at];rows.append(row);at+=im.height+2
   f[:2]=row;row[0]+=im.width+2
  atlas=Image.new('RGBA',(2048 if pieces else 1,at))
  for im,f in pieces:atlas.paste(im,tuple(f[:2]))
  data=dict(version=1,width=WIDTH,height=HEIGHT,keys=records)
  if name=='left':data['leftView']=LEFT
  return data,atlas
def sort_overlaps(records,depths):
 edges={k['code']:set() for k in records}
 for i,(a,x,y,za) in enumerate(depths):
  for b,u,v,zb in depths[i+1:]:
   s,t=max(x,u),max(y,v)
   r,h=min(x+za.shape[1],u+zb.shape[1]),min(y+za.shape[0],v+zb.shape[0])
   if r<=s or h<=t:continue
   aa,bb=za[t-y:h-y,s-x:r-x],zb[t-v:h-v,s-u:r-u]
   overlap=(aa<1)&(bb<1)
   if not np.any(overlap):continue
   if np.median(aa[overlap]-bb[overlap])<0:edges[a].add(b)
   else:edges[b].add(a)
 ordered=[]
 while edges:
  k=next(k for k in records if k['code'] in edges and not edges[k['code']])
  ordered.append(k);del edges[k['code']]
  for e in edges.values():e.discard(k['code'])
 return ordered
def make(shells,views):
 start=time.monotonic();raster=Raster()
 for name in views:
  data,atlas=raster.view(name)
  print(name,atlas.size,sum(bool(k['frames']) for k in data['keys']),round(time.monotonic()-start,2),flush=True)
  if name=='left':
   sys.path.insert(0,str(LIB.parent/'tools'))
   from keyboard_assets import check_left_view
   print('WKL left',check_left_view(data,name),flush=True)
  for color in COLORS:
   folder=HERE/'builds'/(color+'-hose')/'baked'/name
   folder.mkdir(parents=True,exist_ok=True)
   case=shells/(color+'-'+name+'-case.png')
   if not case.exists():raise FileNotFoundError(case)
   assert Image.open(case).size==(WIDTH,HEIGHT)
   shutil.copyfile(case,folder/'case.png')
   if color=='sunflower':
    master=folder/'atlas.png';atlas.save(master,compress_level=5)
   else:shutil.copyfile(master,folder/'atlas.png')
   (folder/'view.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
if __name__=='__main__':make(Path(sys.argv[1]),sys.argv[2:] or VIEWS)
