"""Front edge, paired midtones. Photo RGB is not a material specification."""
from pathlib import Path
from PIL import Image
import numpy as np,json
n=Path(__file__).resolve().parent
j=n/'review'
b=n.parents[1]/'originals/basalt'
outputs=n.parents[5]
def sample(im,pts,r=6,width=2560):
 scale=im.width/width
 def v(x,y):
  u,t,rad=[round(z*scale) for z in (x,y,r)]
  return np.median(np.array(im.crop((u-rad,t-rad,u+rad+1,t+rad+1)))[:,:,:3],axis=(0,1)).astype(int).tolist()
 return [v(x,y) for x,y in pts]
def tone(im):
 row=sample(im,[(470,716),(974,832),(1658,992)])
 face=sample(im,[(440,783),(1000,899),(1850,1111)])
 return dict(rim=row,deltaBR=[b-r for r,g,b in row],wall=face)
img=Image.open(b/'qwertykeys.png')
points=[(935,1440),(1220,2560),(1100,2090)]
official=sample(img,points,15,5120)
study=dict(official=dict(points=points,rim=official,deltaBR=[b-r for r,g,b in official]))
files={'before':outputs/'EVO75-Grey/EVO75-Section6-front.png','trial1':j/'ga-Section6-front.png','trial2':j/'gb-Section6-front.png','after':outputs/'EVO75-Basalt-04/EVO75-Section6-front.png'}
for name,p in files.items():
 if p.exists():study[name]=tone(Image.open(p))
print(study)
(j/'tone.json').write_text(json.dumps(study,indent=2))
