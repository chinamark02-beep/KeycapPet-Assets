from common import *
def smooth(a,s):
 return cv.GaussianBlur(a,(0,0),s,borderType=cv.BORDER_REPLICATE)
def high(a):
 g=grey(a).astype('f')
 h=g-smooth(g,4.8)
 w=np.sqrt(smooth(h*h,5.5)+45)
 return np.rint(np.clip(128+(h/w)*48,0,255)).astype('u1')
def field(a,b,sz=6):
 y,x=np.mgrid[sz//2:H:sz,sz//2:W:sz].astype('f')
 p=np.stack((x,y),2).reshape(-1,1,2)
 opts=dict(winSize=(29,29),maxLevel=2,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,18,.01))
 q,o,err=cv.calcOpticalFlowPyrLK(a,b,p,None,**opts)
 back,o2,e=cv.calcOpticalFlowPyrLK(b,a,q,None,**opts)
 valid=(o*o2).reshape(-1).astype(bool)
 score=np.linalg.norm((back-p)[:,0],axis=1)
 delta=(q-p)[:,0]
 dist=np.linalg.norm(delta,axis=1)
 weight=(valid&(score<1.4)&(dist<10)&(err[:,0]<35)).astype('f')
 # OpenCV leaves the error undefined when a flow sample is rejected.
 use=(weight>0)&np.isfinite(err[:,0])
 weight[~use]=0
 weight[use]/=1+score[use]**2+np.square(err[use,0]/21)
 delta[~np.isfinite(delta)]=0
 gauss=weight.reshape(x.shape)
 flow=delta.reshape(x.shape+(2,))
 local=smooth(flow*gauss[...,None],2)/(smooth(gauss,2)[...,None]+.002)
 gauss/=1+np.sum((flow-local)**2,axis=2)/2.0
 local=smooth(flow*gauss[...,None],1.11)/(smooth(gauss,1.11)[...,None]+.002)
 return cv.resize(local,(W,H),interpolation=cv.INTER_CUBIC)
def gradients(a,b,mask):
 x=high(a).astype('f')[mask]-128;y=high(b).astype('f')[mask]-128
 return round(float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum())),4)
def align(ed,v):
 d,photo,ref,case=paths(ed,v)
 if not (d/'matches.npz').is_file():match(ed,v)
 with np.load(d/'matches.npz') as reg:m=reg['M']
 refi=resize(rgb(ref))
 pic=rgb(photo)
 raw=rgb(d/'aligned.png')
 mask=np.array(Image.open(case/'case.png').getchannel('A'))>250
 flow=field(high(refi),high(raw))
 y,x=np.indices((H,W),dtype='f')
 loc=np.stack((x,y),2)+flow
 coord=transform(loc,m).reshape(H,W,2)
 assert np.all((coord[mask]>0)&(coord[mask]<[pic.shape[1]-1,pic.shape[0]-1])), 'Outside source'
 out=cv.remap(pic,coord,None,cv.INTER_CUBIC)
 score0=gradients(refi,raw,mask)
 score1=gradients(refi,out,mask)
 if score1<score0:out=raw
 report={'initial':score0,'refined':score1,'p95Displacement':round(float(np.percentile(np.linalg.norm(flow[mask],axis=1),95)),2)}
 print(ed,v,report,flush=True)
 Image.fromarray(out).save(d/'registered.png')
 save(d/'registration.json',report)
if __name__=='__main__':
 for arg in sys.argv[1:]:align(*arg.split('/'))
