from pathlib import Path
from PIL import Image
import numpy as np,json,sys
work=Path('work/tyrian05')
dest=Path('outputs/EVO75-Tyrian05')
areas={
 'top rail':[(160,30),(423,27),(740,22),(846,20)],
 'top facing':[(67,386),(385,385),(630,385),(798,384)],
 'front wall':[(158,410),(400,410),(624,410),(807,410)],
 'right wall':[(958,104),(943,183),(919,315)],
}
def sample(key):
 path=work/'OEM.png' if key=='OEM' else dest/'images/EVO75-Tyrian-match.png' if key=='Tyrian' else work/'pilot/images'/('EVO75-'+key+'-match.png')
 im=np.array(Image.open(path).convert('RGB').resize((990,421),Image.Resampling.LANCZOS))
 def patch(x,y):
  return '#'+''.join('%02x'%int(c) for c in np.median(im[y-3:y+4,x-3:x+4],axis=(0,1)))
 result={k:[patch(x,y) for x,y in v] for k,v in areas.items()}
 return result
if __name__=='__main__':
 results={key:sample(key) for key in sys.argv[1:]}
 for k,pts in areas.items():
  print(k)
  for key,v in results.items(): print(key,*v[k])
 if 'Tyrian' in results:
  (dest/'check'/'patches.json').write_text(json.dumps({'sample_xy':areas,'sRGB':results},indent=2))
