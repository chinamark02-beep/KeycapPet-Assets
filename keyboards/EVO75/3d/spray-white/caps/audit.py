"""Verify each actual packed model against the unmodified shell and original prints."""
from fit import np,base,sources,unpack,chunks,primitive,slots,data,sha,mounts,caps,out,json
from collections import Counter
from itertools import combinations

def read(path):
 d,b=unpack(path)
 assert abs(len(b)-d['buffers'][0]['byteLength'])<4
 return d,chunks(d,b)

def get(d,v,n,attr):
 p=primitive(d,n)
 if attr=='indices':return data(d,v,p['indices']).ravel()
 return data(d,v,p['attributes'][attr])

def material(d,v,n):
 m=d['materials'][primitive(d,n)['material']]
 # Compare every material setting, sampler, and embedded texture byte for byte
 # with its independently authored cap. Translate numeric slot IDs to content.
 m=json.loads(json.dumps(m))
 for slot in slots(m):
  tex=d['textures'][slot['index']]
  img=d['images'][tex['source']]
  slot['index']=[d['samplers'][tex['sampler']],sha(v[img['bufferView']])]
 return m

def verify(slug):
 file=out/(slug+'.glb')
 d,v=read(file)
 a,av=read(base)
 folder,ids=sources[slug]
 source=next((caps/folder/'3d/model').glob('*.glb'))
 s,sv=read(source)
 byid={n['name']:n for n in s['nodes'] if 'mesh' in n}
 report=json.loads((out/(slug+'.json')).read_text('utf8'))
 assert report['file']==sha(file.read_bytes()) and report['base']==sha(base.read_bytes()) and report['source']==sha(source.read_bytes())
 floor={'Delete':'F1','PageUp':'KeyQ','PageDown':'KeyA'} if slug in ('supernova','hose') else {}
 assert d['scenes']==a['scenes'] and len(d['nodes'])==len(a['nodes'])
 assert v[:189]==av[:189] and v[254:258]==av[254:258]
 assert d['materials'][:26]==a['materials'][:26]
 assert d['images'][:4]==a['images'][:4] and d['textures'][:4]==a['textures'][:4]
 assert d['meshes'][:58]==a['meshes'][:58] and d['accessors'][:189]==a['accessors'][:189]
 assert len(mounts(d))==80
 selections={k['name']:k['extras']['printId'] for k in mounts(d)}
 assert len(set(selections.values()))==80
 if slug=='supernova':
  expected=json.loads((caps.parent/'keyboards/QK100MK2/3d/pbt06/fit.json').read_text('utf8'))['nova']
  assert sum(i.startswith('C03') for i in selections.values())==48
  assert all(i==expected[k]['art'] for k,i in selections.items() if k not in ('Fn','ShiftRight'))
 if slug=='yakeylt':
  assert all((k['extras']['finish']=='red')==(k['extras']['row']==1) for k in mounts(d))
 if slug=='calkis':
  assert {k['name'] for k in mounts(d) if k['extras']['finish']=='berry'}=={'Escape','Enter'}
 if slug=='hose':
  assert selections['Escape']=='NovelFist' and selections['ShiftRight']=='Shift175'
 # Both smile caps are unique row-specific keys with the same visible label.
 labels=Counter(z['extras']['legend'] for z in mounts(d))
 assert {name for name,n in labels.items() if n>1}=={
   'yakeylt':{'Shift','Alt','笑脸'},'supernova':{'Shift','Alt'},
   'hose':{'Alt'},'calkis':{'Shift','Alt'}}[slug],labels
 loc={n.get('name'):n for n in d['nodes']}
 boxes={}
 err=0.;count=0
 for n,orig in zip(d['nodes'],a['nodes'],strict=True):
  if n.get('extras',{}).get('role')!='key':
   assert n==orig
   continue
  code=n['extras']['code']
  assert code==orig['name']==n['name']
  assert n['matrix']==orig['matrix']==loc[code+' / slider']['matrix']==loc[code+' / fixed']['matrix']
  assert n['extras']['printId']==ids.get(code,code)
  paint=byid[ids.get(code,code)]
  cap=byid[floor.get(code,paint['name'])]
  # C03 F/J have the same row and width, with no locating bar.
  rest_key=orig
  if slug=='supernova' and code in ('KeyF','KeyJ'):
   assert orig['extras']['profile']=='R2-1x1-homing'
   rest_key=next(n for n in mounts(a) if n['name']=='KeyA')
  assert cap['extras']['geometry']==n['extras']['profile']==rest_key['extras']['profile']
  assert paint['extras']['w']==orig['extras']['u'] and paint['extras']['h']==orig['extras']['v']
  assert material(d,v,n)==material(s,sv,paint)
  assert n['extras']['legend']==paint['extras']['label'] and n['extras']['finish']==paint['extras']['color']
  for tag in ['indices','TEXCOORD_0','TEXCOORD_1']:
   assert np.array_equal(get(d,v,n,tag),get(s,sv,cap,tag))
  normals=get(s,sv,cap,'NORMAL')[:,[0,2,1]].copy();normals[:,1]*=-1
  assert np.array_equal(normals,get(d,v,n,'NORMAL'))
  vertices=get(d,v,n,'POSITION');idx=get(d,v,n,'indices')
  rest=get(a,av,rest_key,'POSITION')[get(a,av,rest_key,'indices')]
  assert len(rest)==len(idx) and np.all(np.isfinite(vertices))
  count+=len(idx)//3
  err=max(err,float(np.abs(vertices[idx]-rest).max()))
  # Project the complete fitted cap to XY. AABB separation is conservative,
  # and valid at every press depth because all stems move only in local Z.
  xy=vertices[:,:2]+np.asarray(n['matrix'][12:14])
  boxes[code]=(xy.min(axis=0),xy.max(axis=0))
 assert err<1e-5
 gap,A,B=min((float(np.maximum(hi[0]-lo[1],lo[0]-hi[1]).max()),x,y)
  for ((x,lo),(y,hi)) in combinations(boxes.items(),2))
 assert gap>0,(A,B,gap)
 print(slug,len(boxes),count,err,gap,A,B)
 return dict(file=report['file'],mounts=len(boxes),checkedPairs=len(boxes)*(len(boxes)-1)//2,
   clearanceLowerBoundXYmm=gap,pair=[A,B],maxTriangleCoordinateErrorVsStockMm=err,
   triangles=count,materialMatches=len(boxes),fixedSwitchAndSliderMatches=len(boxes),
   tones=dict(Counter(n['extras']['finish'] for n in mounts(d))),
   compatibility=ids,adaptedProfiles=floor)

if __name__=='__main__':
 checks={slug:verify(slug) for slug in sources}
 (out/'verified.json').write_text(json.dumps(checks,indent=2),'utf8')
