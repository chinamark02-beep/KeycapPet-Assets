"""Fit approved independent cap sets to the original EVO75 Ice Blue GLB.
Run from workspace root with Python and NumPy. No scene or shell regeneration."""
from pathlib import Path
from copy import deepcopy
import struct, sys, json, hashlib
import numpy as np

out=Path("work/evo-white/capfit")
base=Path("outputs/Anodized/models/EVO75-ice.glb")
caps=Path("outputs/KeycapPet/library/keycaps")
redrow=['Backquote', *['Digit'+x for x in '1234567890'], 'Minus', 'Equal','Backspace']
nova=json.loads((caps/'Monster-Supernova/presentation.json').read_text('utf8'))['mounted']
assert len(nova)==48
sources={
 'yakeylt':('TUT-Yakeylt',dict({code:'Red'+code for code in redrow}, Delete='Bottle1', Home='SealRed', PageUp='SmileR3', PageDown='SmileR2', Enter='YakeyltEnter', ShiftRight='Shift175', Fn='Volume125Right')),
 'supernova':('Monster-Supernova',dict(nova,ShiftRight='Shift175')),
 'hose':('Monster-Rubber-Hose',dict(Escape='NovelFist',ShiftRight='Shift175')),
 'calkis':('PBTFans-Calkis',dict(Delete='Delete4',PageUp='PgUp3',PageDown='PgDn2',ShiftRight='Shift175',Escape='EscBerry',Enter='EnterBerry'))
}
sha=lambda b:hashlib.sha256(b).hexdigest()
def unpack(path):
 data=path.read_bytes()
 tag,version,size,end,section=struct.unpack_from('<4sIII4s',data)
 assert tag==b'glTF' and version==2 and size==len(data) and section==b'JSON'
 return json.loads(data[20:20+end]),data[28+end:]
def write(path,d,views):
 b=bytearray()
 for v,data in zip(d['bufferViews'],views,strict=True):
  b.extend(b'\x00'*(-len(b)%4)); v.update(byteLength=len(data),byteOffset=len(b));b.extend(data)
 d['buffers']=[{'byteLength':len(b)}]
 b.extend(b'\x00'*(-len(b)%4))
 j=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
 j+=b' '*(-len(j)%4)
 path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
def chunks(d,b):
 return [b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in d['bufferViews']]
def primitive(d,n):
 p=d['meshes'][n['mesh']]['primitives']
 assert len(p)==1
 return p[0]
def data(d,views,i):
 a=d['accessors'][i]
 assert a.get('byteOffset',0)==0
 return np.frombuffer(views[a['bufferView']],{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]).reshape(a['count'],-1)
def mounts(d):
 return [n for n in d['nodes'] if n.get('extras',{}).get('role')=='key']
def slots(m):
 for k,v in m.items():
  if k.endswith('Texture') and isinstance(v,dict) and 'index' in v:yield v
  elif isinstance(v,dict):yield from slots(v)
def assemble(slug):
 folder,overrides=sources[slug]
 d,b=unpack(base);views=chunks(d,b)
 kit=caps/folder
 kitfile=next((kit/'3d/model').glob('*.glb'))
 s,bin2=unpack(kitfile);sv=chunks(s,bin2)
 byid={q['name']:q for q in s['nodes'] if 'mesh' in q}
 # Keep shell, plate, switches, feet, LED, art, lever and every original axis unmodified.
 keys=mounts(d)
 assert len(keys)==80 and min(n['mesh'] for n in keys)==58
 assert {primitive(d,n)['material'] for n in keys}==set(range(26,106))
 assert [im['bufferView'] for im in d['images'][:4]]==list(range(254,258))
 assert {q['index'] for m in d['materials'][:26] for q in slots(m)}=={0,1,2,3}
 for name in ('textures','images','samplers'):del d[name][4:]
 del d['bufferViews'][258:];del views[258:]
 memo={}
 def import_texture(i):
  if i in memo:return memo[i]
  tex=deepcopy(s['textures'][i])
  im=deepcopy(s['images'][tex['source']])
  views.append(sv[im['bufferView']]);d['bufferViews'].append(dict(buffer=0))
  im['bufferView']=len(views)-1
  tex['source']=len(d['images']);d['images'].append(im)
  dst=s['samplers'][tex['sampler']]
  if dst not in d['samplers']:d['samplers'].append(dst)
  tex['sampler']=d['samplers'].index(dst)
  memo[i]=len(d['textures']);d['textures'].append(tex)
  return memo[i]
 rows={};seen={}
 for n in keys:
  code=n['name'];dest=n['extras'];profile=dest['profile']
  source=overrides.get(code,code)
  donor=byid[source];entry=donor['extras']
  assert entry['w']==dest['u'] and entry['h']==dest['v']
  mesh=donor
  if slug=='supernova' and code in ('KeyF','KeyJ'):
   # The Color 03 sheet is barless; preserve the actual cap profile.
   assert profile=='R2-1x1-homing' and entry['geometry']=='R2-1x1-standard'
   profile=dest['profile']=entry['geometry']
  if entry['geometry']!=profile:
   # These two full-size sets have no R4 Del, R3 PgUp or R2 PgDn. Fit their printed designs to
   # the same kit's compatible 1U CAD, keeping the original two UV channels.
   assert slug in ('supernova','hose') and code in ['Delete','PageUp','PageDown']
   mesh=byid[{'Delete':'F1','PageUp':'KeyQ','PageDown':'KeyA'}[code]]
  assert mesh['extras']['geometry']==profile
  dst=primitive(d,n);src=primitive(s,mesh)
  for attr,index in {**dst['attributes'],'indices':dst['indices']}.items():
   ix=src['indices'] if attr=='indices' else src['attributes'][attr]
   if index in seen:
    assert ix==seen[index]
    continue
   seen[index]=ix
   v=data(s,sv,ix)
   if attr in ('POSITION','NORMAL'):
    v=v[:,[0,2,1]].copy();v[:,1]*=-1
    if attr=='POSITION':v*=1000;v[:,2]-=1.1
   a=d['accessors'][index]
   assert a['componentType']==s['accessors'][ix]['componentType']
   a.update(count=len(v),min=v.min(axis=0).tolist(),max=v.max(axis=0).tolist())
   views[a['bufferView']]=v.tobytes()
  mat=deepcopy(s['materials'][primitive(s,donor)['material']])
  for t in slots(mat):t['index']=import_texture(t['index'])
  for ext in mat.get('extensions',{}):
   if ext not in d['extensionsUsed']:d['extensionsUsed'].append(ext)
  d['materials'][dst['material']]=mat
  dest.update(printId=source,kit=folder,legend=entry['label'],finish=entry['color'])
  rows[code]=dict(key=source,profile=profile,donorGeometry=mesh['name'],material=mat['name'],legend=entry['label'])
  if source!=mesh['name']:rows[code]['artAdaptedFrom']=entry['geometry']
 assert set(seen)==set(range(189,254))
 path=out/(slug+'.glb')
 write(path,d,views)
 report=dict(base=sha(base.read_bytes()),source=sha(kitfile.read_bytes()),file=sha(path.read_bytes()),keys=rows)
 (out/(slug+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
 print(path,len(keys),len(d['images']))
if __name__=='__main__':
 out.mkdir(exist_ok=True,parents=True)
 for slug in sys.argv[1:] or sources:assemble(slug)
