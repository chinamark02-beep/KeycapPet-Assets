"""Read linear-view selections from object masks. Report sRGB appearance only."""
import json, sys
import numpy as np
from pathlib import Path
from PIL import Image

index={'deck':[255,0,0],'front':[0,255,0],'side':[0,0,255],'return':[255,255,0],
       'weight':[0,255,255],'keys':[255,0,255]}
def load(file):return np.asarray(Image.open(file).convert('RGBA'))
def sample(root,version):
 out={}
 base=root/'base'
 target=root/version
 old=json.loads((base/'capture.json').read_text('utf8'))
 new=json.loads((target/'capture.json').read_text('utf8')) if (target/'capture.json').exists() else {}
 for mask in sorted(target.glob('*-mask.png')):
  pose=mask.stem[:-5]
  seg=load(mask)
  ref=load(base/mask.name)
  image=load(target/(pose+'.png'))
  original=load(base/(pose+'.png'))
  rgb=image[:,:,:3]
  row=out[pose]={}
  row['maskDiff']=int(np.count_nonzero((seg!=ref).any(axis=-1)))
  row['alphaDiff']=int(np.count_nonzero(image[:,:,3]!=original[:,:,3]))
  if pose in new:
   row['cameraDiff']=int(any(old[pose][field]!=new[pose][field] for field in ('projection','viewMatrix','rig')))
  for name,code in index.items():
   sel=np.all(seg==code+[255],2)
   n=int(sel.sum())
   if n<80:continue
   values=rgb[sel]
   light=np.mean(values,1)
   change=np.max(np.abs(values.astype('i')-original[:,:,:3][sel].astype('i')),axis=1)
   row[name]=dict(n=n,q=np.percentile(light,[5,25,50,75,95]).round(1).tolist(),
                  median=np.median(values,0).tolist(),white=round(float((values.max(1)>=254).mean()),5),
                  changed=int(np.count_nonzero(change>2)))
 print(version)
 for v,z in out.items():print(v,*[s+str(a['q'][::2])+'/'+str(a['white']) for s,a in z.items() if type(a)==dict and s!='keys'],z.get('keys',{}).get('changed','-'))
 (target/'readings.json').write_text(json.dumps(out,indent=2),'utf8')
 return out
if __name__=='__main__':
 for version in sys.argv[2:]:sample(Path(sys.argv[1]),version)
