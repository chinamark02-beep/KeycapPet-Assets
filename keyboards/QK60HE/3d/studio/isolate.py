"""Find overlapping caps and schedule independent camera masks for their hidden faces."""
from pathlib import Path
import json, numpy as np, sys
from graphlib import TopologicalSorter
from PIL import Image

def layers(folder,f):
 out=[]
 with (folder/f'pose{f}.bin').open('rb') as stream:
  for i in range(61):
   x,y,w,h=map(int,np.fromfile(stream,'<i4',4))
   a,b=np.fromfile(stream,'u1',2*w*h).reshape(2,h,w)
   assert (a>=b).all()
   out.append((x,y,w,h,a,b))
  assert not stream.read(1)
 return out
def overlaps(a,b):
 x,y,w,h,am,av=a
 u,v,l,k,bm,bv=b
 i,j=max(x,u),max(y,v)
 r,t=min(x+w,u+l),min(y+h,v+k)
 if i>=r or j>=t:return None
 sa=np.s_[j-y:t-y,i-x:r-x]
 sb=np.s_[j-v:t-v,i-u:r-u]
 overlap=(am[sa]>0)&(bm[sb]>0)
 if not overlap.any():return None
 return int(av[sa][overlap].sum())-int(bv[sb][overlap].sum())
def plan(folder):
 weighted={}
 jobs=[]
 for f in range(7):
  tiles=layers(folder,f)
  hidden=[i for i,a in enumerate(tiles) if np.any(a[4]>a[5])]
  graph={i:set() for i in hidden}
  for i,a in enumerate(tiles):
   for j,b in enumerate(tiles[:i]):
    d=overlaps(a,b)
    if d is None:continue
    weighted[(i,j)]=weighted.get((i,j),0)+d
    if i in graph and j in graph:
     graph[i].add(j)
     graph[j].add(i)
  colors={}
  while len(colors)<len(hidden):
   def adjacent(i):return {colors[j] for j in graph[i] if j in colors}
   i=max((k for k in hidden if k not in colors),key=lambda k:(len(adjacent(k)),len(graph[k])))
   colors[i]=next(c for c in range(61) if c not in adjacent(i))
  for c in sorted(set(colors.values())):
   job=dict(name=f'gap{f}_{c}',pose=f,members=[k+1 for k in hidden if colors[k]==c])
   mask=np.zeros((944,1680),np.uint8)
   for k in job['members']:
    x,y,w,h,a,b=tiles[k-1]
    mask[y:y+h,x:x+w][a>b]=255
   # Keep primary rays along both sides of the seam to support the denoiser.
   import cv2
   mask=cv2.dilate(mask,np.ones((11,11),np.uint8))
   Image.fromarray(mask).save(folder/(job['name']+'-mask.png'))
   jobs.append(job)
 # Use votes across the whole travel. A centroid sort fails at the ends of space.
 graph={i:set() for i in range(61)}
 for (i,j),d in sorted(weighted.items(),key=lambda p:-abs(p[1])):
  if not d:continue
  first,last=(j,i) if d>0 else (i,j)
  graph[last].add(first)
  try:TopologicalSorter(graph).prepare()
  except ValueError:
   graph[last].remove(first)
   if abs(d)>255*15:raise
 order=list(TopologicalSorter(graph).static_order())
 (folder/'order.json').write_text(json.dumps(order))
 (folder/'groups.json').write_text(json.dumps(jobs,indent=1))
 print(folder.name,len(jobs),'isolation passes',len(weighted),'contacts')
if __name__=='__main__':
 for p in Path(sys.argv[1]).glob('*/pose6.bin'):
  if (p.parent/'camera.json').is_file():plan(p.parent)