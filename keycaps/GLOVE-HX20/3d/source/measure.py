from pathlib import Path
from PIL import Image
import numpy as np,json,sys
X=Path('work/hx20')
load=lambda f:json.loads(f.read_text('utf8'))
ref=load(X/'ref/reference.json')['photos']
jpg=load(X/'ref/reference-jpg.json')['photos']
def convert(name,state):
 d=X/name if name!='final' else Path('outputs/HX20-EVO75')
 coords=load(d/'check'/f'01-qa-{state}.json')
 im=np.array(Image.open(d/'images'/f'01-qa-{state}.png').convert('RGB'))
 k=im.shape[1]/1500
 def sample(code,x,y,w,h,field='corners',p=50):
  c=np.array(coords[code][field])
  if field=='corners':point=(c[0]*(1-x)+c[1]*x)*(1-y)+(c[3]*(1-x)+c[2]*x)*y
  else:point=c+np.array([x,y])*k
  x,y=np.rint(point).astype(int);dx,dy=round(w*k),round(h*k)
  px=im[y-dy:y+dy+1,x-dx:x+dx+1,:].reshape(-1,3)
  assert len(px)>0,code
  return np.percentile(px,p,axis=0)
 def data(code):
  return {'top':sample(code,.5,.725,6,9),'wall':sample(code,28,0,5,3,'wall'),'dots':sample(code,.5,.21,39,18,p=85),'led':sample(code,0,0,5,3,'top'),'ledFront':sample(code,0,0,5,4,'wall')}
 alpha={code:data('Digit'+code if code.isnumeric() else 'Key'+code) for code in '12QWASZX'}
 grp={'alpha.'+g:np.median([v[g] for v in alpha.values()],axis=0) for g in next(iter(alpha.values()))}
 for code,n,x,y,w,h in [('Tab','tab',.51,.19,52,9),('CapsLock','printer',.47,.14,55,8),('ShiftLeft','shift',.72,.53,33,22),('AltLeft','rec',.52,.17,24,9),('ControlLeft','push',.51,.08,30,4),('MetaLeft','drive',.54,.72,19,7),('Space','space',.21,.51,43,17)]:
  grp[n+'.top']=sample(code,x,y,w,h)
 grp['tab.grid']=sample('Tab',.51,.19,52,9,p=10)
 return {k:np.rint(v).astype(int).tolist() for k,v in grp.items()}
def photoval(ph):return {k:v['median'] for k,v in ph['samples'].items() if k.startswith('alpha.') or k.endswith('.top')}
def allrounds(names):
 cards={'ref7':photoval(ref['7']),'ref1':photoval(ref['1']),'jpg2':photoval(jpg['2']),'jpg3':photoval(jpg['3'])}
 for n in names:
  for state in ('on','off'):
   cards[n+state]=convert(n,state)
 for key in cards[names[0]+'on']:
  print(key,' '.join('/'.join(str(round(i)) for i in cards[n].get(key,[])) or '-' for n in ['ref7','ref1']+[i+'on' for i in names]+[names[-1]+'off']))
 (X/'metrics.json').write_text(json.dumps(cards,indent=1),'utf8')
if __name__=='__main__':allrounds(sys.argv[1:])
