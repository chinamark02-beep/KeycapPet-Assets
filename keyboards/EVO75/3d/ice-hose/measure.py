"""Measure corresponding 7 px (at 990) sRGB medians; no pixels copied into materials."""
from pathlib import Path
from PIL import Image
import numpy as np,json,sys
root=Path('work/ice-hose')
dest=Path('outputs/EVO75-Hose')
areas={
 'top rail':[(160,30),(423,27),(740,22),(846,20)],
 'top facing':[(67,386),(385,385),(630,385),(798,384)],
 'front wall':[(158,410),(400,410),(624,410),(807,410)],
 'right wall':[(958,104),(943,183),(919,315)],
}
def sample(im):
 im=np.asarray(Image.open(im).convert('RGB').resize((990,421),Image.Resampling.LANCZOS))
 def patch(x,y):return np.median(im[y-3:y+4,x-3:x+4],axis=(0,1)).astype(int).tolist()
 return {k:[patch(x,y) for x,y in v] for k,v in areas.items()}
def diff(ref,s):
 delta=np.array([np.mean(np.subtract(s[k],ref[k]),axis=0) for k in areas])
 return [' '.join('%+d'%v for v in row) for row in np.round(delta)]
if __name__=='__main__':
 results={}
 for k in ['ice','sage','light','gold','basalt','tyrian']:
  ref=sample(root/'reference'/(k+'.png'))
  results[k]={'reference':ref}
  for tag in sys.argv[1:]:
   p=(dest if tag=='final' else root/tag)/'images'/('EVO75-'+k+'-match.png')
   if p.exists():
    s=sample(p);results[k][tag]=s
    print(k,tag,*diff(ref,s),sep=' | ')
 (dest/'check'/'coating.json').write_text(json.dumps({'sample_xy':areas,'sRGB':results},indent=2))
