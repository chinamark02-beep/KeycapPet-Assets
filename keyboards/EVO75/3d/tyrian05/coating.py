"""Run from the checkout. All numbers are linear-light PBR parameters."""
import json,struct,sys,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[5]
old=root/'Anodized/models/EVO75-tyrian.glb'
out=root/'EVO75-Tyrian05'
work=root.parent/'work/tyrian05'
palettes={
'Tyrian':([.08,.0575,.092],[.145,.11,.164],.879,.419),
'F':([.08,.059,.092],[.144,.112,.163],.88,.416),
'E':([.081,.059,.094],[.136,.103,.152],.863,.423),
'C':([.079,.059,.090],[.131,.097,.151],.877,.391),
'D':([.085,.060,.100],[.144,.107,.166],.91,.44),
'A':([.085,.061,.103],[.098,.071,.122],.77,.489),
'B':([.061,.041,.075],[.076,.05,.093],.83,.54)
}
def unpack(b):
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[20+n:]
def paint(key,target):
 upper,lower,metal,rough=palettes[key]
 d,body=unpack(old.read_bytes())
 changed=[]
 for mat in d['materials']:
  name=mat['name']
  if key=='Tyrian' and name in ('halo','violet'):
   # 04.halo is the thin dark-red ring; the inner 04.socket is silver.
   p=mat['pbrMetallicRoughness']
   rgb,metallic,r={'halo':([.173,.0072,.0107],.26,.32),'violet':([.525,.481,.579],.812,.287)}[name]
   p.update(baseColorFactor=rgb+[1],metallicFactor=metallic,roughnessFactor=r)
  if name in ('anod','base.bottom'):
   p=mat['pbrMetallicRoughness']
   p.update(baseColorFactor=(upper if name=='anod' else lower)+[1],metallicFactor=metal,roughnessFactor=rough)
   changed.append(name)
 assert sorted(changed)==['anod','base.bottom']
 data=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
 data+=b' '*(-len(data)%4)
 target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(data)+len(body),len(data),b'JSON')+data+body)
 print(key,target)
if __name__=='__main__':
 for key in sys.argv[1:]:
  target=work/(key+'.glb')
  if key=='Tyrian':
   (out/'models').mkdir(exist_ok=True,parents=True)
   target=out/'models/EVO75-Tyrian.glb'
   shutil.copyfile(old,out/'models/EVO75-Prior.glb')
  else: work.mkdir(exist_ok=True,parents=True)
  paint(key,target)
