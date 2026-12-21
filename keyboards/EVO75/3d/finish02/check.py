"""Check same-camera finish variants against the unmodified assembly and the source cap sets."""
import json,hashlib,struct
import numpy as np
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
out=here.parents[5]/'EVO75-Studio';j=here/'review'
library=here.parents[3]/'keycaps'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def glb(p):
 s=p.read_bytes()
 magic,version,total,n=struct.unpack('<4sIII',s[:16]);assert magic==b'glTF' and version==2 and total==len(s)
 doc=json.loads(s[20:20+n]);buf=s[28+n:]
 def att(i):
  a=doc["accessors"][i];v=doc["bufferViews"][a["bufferView"]]
  off=v.get("byteOffset",0)+a.get("byteOffset",0)
  count=a["count"]*{"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]
  return np.frombuffer(buf,dtype={5123:"<u2",5125:"<u4",5126:"<f4",5121:"u1"}[a["componentType"]],count=count,offset=off)
 data={};keys=[];roles={}
 for node in doc['nodes']:
  if 'mesh' not in node:continue
  name=node['name']
  m=doc['meshes'][node['mesh']]['primitives'][0]
  attrs=m['attributes']
  extras=node.get('extras',{})
  data[name]=(sha(att(attrs['POSITION']).tobytes()),sha(att(m['indices']).tobytes()),node.get('matrix'))
  if extras.get('role')=='key':
   mat=doc['materials'][m['material']]
   assert 'baseColorTexture' in mat['pbrMetallicRoughness'] or name=='Space'
   assert name==extras['code'] and 'TEXCOORD_0' in attrs
   keys.append(extras);roles[name]=mat['name']
 assert len(keys)==80 and len(data)==391
 return data,keys,roles
ref,_,_=glb(out.parent/'EVO75-Tyrian.glb')
result={}
for variant in ['Tyrian','Polatute','Camera']:
 p=out/('EVO75-'+variant+'.glb')
 data,keys,roles=glb(p)
 changed=[k for k in ref if data[k]!=ref[k]]
 assert not changed,changed
 folder=library/('EVO75-Tyrian' if variant=='Tyrian' else 'TUT-Polatute')
 stock={k['id']:k for k in read(folder/'kit.json')['keys']}
 used=set();diff={}
 for key in keys:
  name=key['code'];k=stock[key['printId']]
  assert k['id'] not in used
  used.add(k['id'])
  assert (k['row'],k['w'],k['h'])==([4,4,3,2,1,1][key['row']],key['u'],key['v'])
  assert roles[name].split('/')[-1]==(k['id'] if k.get('art') else 'blank') and k['color'] in roles[name],(k['id'],roles[name])
  if name!=k['id']:diff[name]=k['id']
 im=np.asarray(Image.open(out/('EVO75-'+variant+'-typing.png')).convert('RGB'))
 assert im.shape==(1220,2544,3)
 info=dict(usedCaps=len(used),remaps=diff,changedGeometryOrPosition=len(changed),max99_9=np.percentile(im.reshape(-1,3),99.9,axis=0).tolist(),pixelsWithClippedChannel=int((im.max(2)==255).sum()),sha256=sha(p.read_bytes()))
 result[variant]=info
 print(variant,info)
result['cameras']=sha((j/'cameras.json').read_bytes())
(j/'assembly-check.json').write_text(json.dumps(result,indent=2))
