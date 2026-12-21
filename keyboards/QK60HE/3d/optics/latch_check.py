"""Compare the two exported STEP parts and sample the corresponding GLB skins.
Usage: python latch_check.py [directory with original F.step, F.glb and frame.json].
"""
from make import *
import struct
original=Path(sys.argv[1]) if len(sys.argv)>1 else out.parents[6]/'work/qk-f/latch'
file='QK60HE-F'
final=out.parents[5]
def step(folder):
 r=STEPControl_Reader()
 r.ReadFile(str(folder/(file+'.step')));r.TransferRoots()
 all_parts=list(pieces(r.OneShape()))
 assert len(all_parts)==83
 result={}
 for body in all_parts:
  x,y,z,u,v,w=extent(body)
  if abs(y-18.025839)<.01 and abs(w-9.245412)<.01 and abs(z-1.15)<.01:
   result['L' if x<0 else 'R']=body
 assert len(result)==2
 return result
def load_glb(folder):
 b=(folder/(file+'.glb')).read_bytes()
 offset=20+struct.unpack_from('<I',b,12)[0]
 gltf=json.loads(b[20:offset])
 def array(idx):
  a=gltf['accessors'][idx]; v=gltf['bufferViews'][a['bufferView']]
  pos=offset+8+v.get('byteOffset',0)+a.get('byteOffset',0)
  stride=3 if a['type']=='VEC3' else 1
  assert v.get('byteStride',0) in (0,4*stride)
  return np.frombuffer(b,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*stride,offset=pos)
 m={}
 for s in 'LR':
  node=next(n for n in gltf['nodes'] if n.get('name')=='Side_heel_'+s)
  p=gltf['meshes'][node['mesh']]['primitives'][0]
  xyz=array(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
  m[s]=xyz[array(p['indices']).reshape(-1,3)]
 return m
def heights(tri,sign):
 # Vertical lines through the ledge from the tray to clear space. A clean
 # solid must have a single interval, even where the sloped face cuts in.
 a,b,c=tri.transpose(1,0,2);u=b-a;v=c-a
 det=u[:,0]*v[:,1]-v[:,0]*u[:,1]
 det[abs(det)<1e-12]=np.nan
 n=missing=0;peak=0
 for x in np.linspace(145.42,148.94,45):
  y=np.linspace(21,27,121)
  dx=(sign*x-a[:,0,None]);dy=y-a[:,1,None]
  i=(dx*v[:,1,None]-dy*v[:,0,None])/det[:,None]
  j=(dy*u[:,0,None]-dx*u[:,1,None])/det[:,None]
  z=a[:,2,None]+i*u[:,2,None]+j*v[:,2,None]
  ok=(i>=-1e-9)&(j>=-1e-9)&(i+j<=1.000000001)
  for row in np.where(ok,z,np.nan).T:
   h=np.unique(row[np.isfinite(row)].round(5))
   if len(h)<2:missing+=1
   if len(h)>2:
    n+=1
    peak=max(peak,float(h[-1]-h[-2]))
 return dict(samples=45*121,missing=missing,extra_skin=n,max_skin_thickness_mm=round(peak,5))
before=step(original);after=step(out)
ma,mb=load_glb(original),load_glb(final)
logs={}
for s in 'LR':
 a,b=before[s],after[s]
 removed=BRepAlgoAPI_Cut(a,b).Shape();added=BRepAlgoAPI_Cut(b,a).Shape()
 lo,hi=heights(ma[s],1 if s=='R' else -1),heights(mb[s],1 if s=='R' else -1)
 bounds=extent(removed)
 log=dict(step_added_mm3=vol(added),step_removed_mm3=vol(removed),removed_xyz_extents_mm=list(bounds),old_glb=lo,new_glb=hi)
 print(s,log)
 assert abs(vol(added))<1e-7 and 0<vol(removed)<2 and bounds[2]>8.983 and bounds[5]<9.246
 assert lo['extra_skin']>0 and hi['extra_skin']==hi['missing']==0
 logs[s]=log
a,b=(json.loads((p/'frame.json').read_text()) for p in (original,out))
changes=[g['id'] for g,h in zip(a,b,strict=True) if any(g[attr]!=h[attr] for attr in ('id','p','i','n'))]
assert set(changes)=={'Side_heel_L','Side_heel_R'}
logs['changed_shell_geometry']=changes
(out/'latch-check.json').write_text(json.dumps(logs,indent=2))
