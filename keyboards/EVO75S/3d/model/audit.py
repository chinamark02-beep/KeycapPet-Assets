"""Audit the actual GLB and the copy of the data embedded in the portable viewer."""
from pathlib import Path
from itertools import combinations
import json,hashlib,math,struct,base64
import numpy as np
here=Path(__file__).resolve().parent
j=here.parent/'review';v=here.parents[1];out=v.parents[3]/'EVO75S-StarGrey'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
dest=out/'EVO75S-StarGrey.glb'
src=dest.read_bytes()
magic,version,length,n,tag=struct.unpack('<4sIIII',src[:20])
assert magic==b'glTF' and version==2 and length==len(src)
doc=json.loads(src[20:20+n])
payload=memoryview(src)[28+n:]
nodes=doc['nodes'];active=[o for o in nodes if 'mesh' in o]
keys=[o for o in active if o.get('extras',{}).get('role')=='key']
assert len(active)==read(here.parent/'studio01/review/EVO75S-StarGrey-reload.json')['count']
cad=read(j/'cad.json')
assert digest(here/'EVO75S-StarGrey.step')==cad['stepSha256']
assert set(cad['parts'])<={o['name'] for o in active}
kit=read(v.parents[1]/'keycaps/EVO75S-StarGrey/kit.json')
assert len(keys)==80 and {o['name'] for o in keys}=={k['id'] for k in kit['keys']}
assert len(set(o['extras']['profile'] for o in keys))==13
assert len([o for o in active if o.get('extras',{}).get('role')=='stem' and 'cross' in o['name']])==80
def attribute(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
 t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
 c={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]
 assert 'byteStride' not in v or v['byteStride']==np.dtype(t).itemsize*c
 return np.frombuffer(payload,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
triangles=0;extents=[]
for o in active:
 p=doc['meshes'][o['mesh']]['primitives'][0]
 a=attribute(p['attributes']['POSITION']);b=attribute(p['attributes']['NORMAL'])
 assert np.all(np.isfinite(a)) and np.all(np.isfinite(b))
 idx=attribute(p['indices']);assert idx.max()<len(a)
 triangles+=idx.size//3
 if o in keys:
  k=o['extras'];origin=np.array(o['matrix'][12:15])
  assert np.allclose(origin,[k['x'],-k['y'],0])
  if k['code']!='Space':assert 'baseColorTexture' in doc['materials'][p['material']]['pbrMetallicRoughness']
  extents.append((k['code'],a.min(0)[:2]+origin[:2],a.max(0)[:2]+origin[:2]))
gap=min(max(np.maximum(a,c)-np.minimum(b,d)) for (_,a,b),(_,c,d) in combinations(extents,2))
assert gap>0.
angle=math.degrees(math.asin(nodes[-1]['matrix'][5]*1000))
assert abs(angle-7)<.00001
foot=[]
for o in active:
 if o['name'] in [f'07.foot.{i}' for i in range(4)]:
  p=doc['meshes'][o['mesh']]['primitives'][0]
  a=attribute(p['attributes']['POSITION'])
  foot.append((a[:,1]*math.sin(math.radians(7))+a[:,2]*math.cos(math.radians(7))).min())
assert len(foot)==4 and np.ptp(foot)<.002
depth=read(j/'profile.json')
assert min(np.diff(np.array(depth)[:,1]))>0
page=out/'EVO75S-StarGrey.html'
text=page.read_text('utf8')
assert '__WEIGHT__' not in text and '__CAPDATA__' not in text
assert base64.b64encode((v.parents[1]/'keycaps/EVO75S-StarGrey/3d/model/evo75s-stargrey.glb').read_bytes()).decode() in text
assert all(part['p'] in text for part in read(here/'body.json'))
for source in read(v/'originals/sources.json').values():assert digest(v/source['path'])==source['sha256']
summary=dict(nodes=len(nodes),meshInstances=len(active),keys=len(keys),profiles=13,materials=len(doc['materials']),triangles=triangles,stepSolids=cad['solids'],stepIntersections=len(cad['overlaps']),sampleCount=len(depth),pitchDegrees=angle,minKeyAabbGapMm=float(gap),footSpreadMm=float(np.ptp(foot)),widthErrorMm=abs(read(here.parent/'studio01/review/EVO75S-StarGrey-reload.json')['size'][0]*1000-323.35))
print(summary)
summary['artifacts']={p.name:digest(p) for p in [page,dest,here/'EVO75S-StarGrey.step',*sorted(out.glob('EVO75S-StarGrey*.png'))]}
(j/'assembly.json').write_text(json.dumps(summary,indent=2))
