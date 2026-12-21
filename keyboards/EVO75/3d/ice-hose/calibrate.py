"""Per-finish linear PBR parameters for matching the vendor studio shots."""
from pathlib import Path
import json,struct,hashlib
folder=Path("outputs/EVO75-Hose")
dst=folder/'calibrated'
dst.mkdir(exist_ok=True)
params={
'ice':([.246,.350,.426],.861,.421),
'sage':([.217,.295,.174],.861,.421),
'light':([.224,.194,.173],.861,.421),
'gold':([.213,.162,.128],.861,.421),
'basalt':([.066,.071,.075],.863,.44)}
def apply(key,path,out):
 b=path.read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+n])
 changed={}
 if key!='tyrian':
  rgb,m,r=params[key]
  for mat in g['materials']:
   name=mat['name']
   if name not in ('anod','base.bottom'):continue
   p=mat['pbrMetallicRoughness'];bottom=name=='base.bottom'
   p['baseColorFactor']=([round((v+c)*.5,6) for v,c in zip(p['baseColorFactor'],rgb)] if bottom else rgb)+[1]
   p['metallicFactor']=.81 if bottom else m
   p['roughnessFactor']=.43 if bottom else r
   changed[name]=p
  assert len(changed)==2
  data=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
  data+=b' '*(-len(data)%4)
  b=struct.pack('<4sIII4s',b'glTF',2,len(b)-n+len(data),len(data),b'JSON')+data+b[20+n:]
 out.write_bytes(b)
 return {'input':hashlib.sha256(path.read_bytes()).hexdigest(),'output':hashlib.sha256(b).hexdigest(),'changed':changed}
records={}
for key in [*params,'tyrian']:
 file='EVO75-'+key+'.glb'
 records[key]=apply(key,folder/'models'/file,dst/file)
out=Path('work/ice-hose/control-model');out.mkdir(exist_ok=True)
apply('ice',Path("outputs/BlueStudio/models/EVO75-ice.glb"),out/'EVO75-ice.glb')
(folder/'check/calibrated.json').write_text(json.dumps(records,indent=2))
