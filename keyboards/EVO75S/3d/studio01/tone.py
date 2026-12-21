"""Projected colour checks in sRGB code values. Differences are image-domain evidence."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
j=here/'review'
out=here.parents[5]/'EVO75S-StarGrey'
src=here.parents[1]/'originals/star.jpg'
points={'rim':[(387,970),(653,842),(887,729)],'face':[(392,1002),(655,873),(884,765)]}
points={k:[(round(x*3000/1536),round(y*3000/1536)) for x,y in pts] for k,pts in points.items()}
def read(p,name):
 im=Image.open(p)
 a=np.asarray(im)
 r=im.width/(3000 if name=='source' else 2100)
 off=0 if name=='source' else np.array([231,531])
 def median(pt):
  x,y=np.rint((np.array(pt)-off)*r).astype(int);n=round(4*r)
  return np.median(a[y-n:y+n+1,x-n:x+n+1,:3],axis=(0,1)).astype(int).tolist()
 return {k:list(map(median,pts)) for k,pts in points.items()}
d=dict(points=points)
for name,p in [('source',src),('trial',j/'sc-StarGrey-overlook.png'),('final',out/'EVO75S-StarGrey-overlook.png')]:
 if p.exists():d[name]=read(p,name)
print(d)
(j/'tone.json').write_text(json.dumps(d,indent=2))
