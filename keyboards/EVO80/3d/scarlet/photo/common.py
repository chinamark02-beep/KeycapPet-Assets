from pathlib import Path
import sys,os,json,hashlib
import numpy as np
from PIL import Image
import cv2 as cv
cv.setNumThreads(5)
here=Path(os.environ['EVO_PHOTO_TEMP'])
work=Path(os.environ['EVO_PHOTO_CACHE'])
evening=Path(os.environ['EVO_PHOTO_STUDIO'])
photos=Path(__file__).resolve().parent/'plates'
built=Path(os.environ['EVO_PHOTO_BASE'])
styles={'Ancore':('ancore-light','evo80-ancore-light'),'Owner':('owner-mix','evo80')}
W,H=1680,720
def rgb(p):
 with Image.open(p) as im:return np.array(im.convert('RGB'))
def resize(a,sz=(W,H)):return cv.resize(a,sz,interpolation=cv.INTER_AREA)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,d):p.write_text(json.dumps(d,indent=1,ensure_ascii=False),encoding='utf8')
def grey(a):return cv.cvtColor(a,cv.COLOR_RGB2GRAY)
def contrast(a):return cv.createCLAHE(clipLimit=3,tileGridSize=(18,9)).apply(grey(a))
def paths(ed,v):
 d=here/ed/v
 d.mkdir(exist_ok=True,parents=True)
 photo=next((photos/ed).glob(v+'.*'))
 ref=evening/(ed+'-'+v+'.png')
 case=built/styles[ed][0]/'baked'/v
 return d,photo,ref,case
def transform(p,M):return cv.perspectiveTransform(np.float32(p).reshape(-1,1,2),M).reshape(-1,2)
def match(ed,v):
 d,photo,ref,case=paths(ed,v)
 model=resize(rgb(ref))
 pic=rgb(photo)
 sift=cv.SIFT_create(nfeatures=12000,contrastThreshold=.012,edgeThreshold=14)
 ka,des=sift.detectAndCompute(contrast(model),None)
 kb,des2=sift.detectAndCompute(contrast(pic),None)
 pairs=cv.BFMatcher().knnMatch(des,des2,k=2)
 good=[m for m,n in pairs if m.distance < .8*n.distance]
 a=np.float32([ka[m.queryIdx].pt for m in good]);b=np.float32([kb[m.trainIdx].pt for m in good])
 M,inl=cv.findHomography(a,b,cv.USAC_MAGSAC,6,maxIters=10000,confidence=.999)
 # Reject degenerate homographies on repeated details (especially feet and rear screws).
 corners=np.float32([[0,0],[W,0],[W,H],[0,H]])
 expected=np.float64([pic.shape[1]/W,pic.shape[0]/H])
 if M is None or np.max(np.abs(transform(corners,M)/expected-corners))>195 or inl.sum()<22:
  delta=b/expected-a
  kept=delta[np.linalg.norm(delta,axis=1)<9]
  assert len(kept)>=5,(ed,v,'not enough fixed-view anchors')
  dx,dy=np.median(kept,axis=0)
  M=np.diag([*expected,1.])
  M[:2,2]=np.array([dx,dy])*expected
 err=np.linalg.norm(transform(b,np.linalg.inv(M))-a,axis=1)
 np.savez(d/'matches.npz',M=M,a=a,b=b)
 aligned=cv.warpPerspective(pic,M,(W,H),flags=cv.INTER_CUBIC|cv.WARP_INVERSE_MAP)
 Image.fromarray(aligned).save(d/'aligned.png')
 print(ed,v,len(a),'inliers (<2/5/12px)',*[int(sum(err<k)) for k in (2,5,12)],'corner map',transform([[0,0],[W,0],[W,H],[0,H]],M).round().astype(int).ravel().tolist(),'mean',round(abs(grey(aligned).astype(float)-grey(model)).mean(),2))
