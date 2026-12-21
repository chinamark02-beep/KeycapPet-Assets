from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
import numpy as np,cv2,sys
base=Path(__file__).resolve().parent
root=base.parents[5]
wd=root.parent/'work/qk-f'
def read(i,w=528):
 a=ImageOps.exif_transpose(Image.open(next((root/'QK60HE-Linebook/lines').glob(f'{i:02}-*.jpg')))).convert('L')
 b=Image.open(wd/f'line{i:02}.png').convert('L')
 size=(w,round(w*a.height/a.width))
 def lines(im):
  v=cv2.resize(np.uint8(im),size,interpolation=cv2.INTER_AREA)
  return np.minimum(1,(255-v.astype(float))*max(1.6,im.width/w*.77)/240)
 x,y=lines(a),lines(b)
 return Image.fromarray(np.uint8(255-np.stack([239*y+22*x,87*y+164*x,69*y+201*x],2).clip(0,255)))
if __name__=='__main__':
 r=Image.new('RGB',(3*530,2*234+6*403),'#e8e6e4')
 for i in range(22):
  I=read(i+1);a=(i%3)*530;b=234*min(i//3,2)+403*max(0,i//3-2);r.paste(I,(a,b))
  ImageDraw.Draw(r).text((a+4,b+5),str(i+1),fill='#0f201d')
 for a,b,n in [(0,468,'a'),(468,1677,'b'),(1677,2886,'c')]:r.crop((0,a,1590,b)).save(wd/('review-'+n+'.png'))
