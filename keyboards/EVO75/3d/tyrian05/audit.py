"""Verify that the preview is a material-only variant of the approved assembly."""
from coating import old,out,work,unpack,here
from pathlib import Path
from PIL import Image
import hashlib,json
read=lambda path:json.loads(path.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=here.parents[1]/'originals'
entry=read(source/'sources.json')['04']
assert sha(source/'official/04.png')==entry['sha256']
p=out/'models/EVO75-Tyrian.glb'
assert sha(out/'models/EVO75-Prior.glb')==sha(old)
a,b=unpack(old.read_bytes());x,y=unpack(p.read_bytes())
assert b==y
m0,m1=a.pop('materials'),x.pop('materials')
assert a==x and len(m0)==len(m1)
changes={}
for m,n in zip(m0,m1):
 if m==n:continue
 changes[m['name']]=[m,n]
assert sorted(changes)==['anod','base.bottom','halo','violet']
report=read(out/'check/EVO75-Tyrian.json')
original=read(old.parent.parent/'check/EVO75-tyrian.json')
for k in ('samples','nMeshes','exposure','floor'): assert original[k]==report[k]
for key,c in original['cameras'].items():assert c==report['cameras'][key],key
same=[read(work/'proof/check'/('EVO75-'+key+'.json')) for key in ('Prior','Tyrian')]
for k in ('cameras','samples','exposure','floor'): assert same[0][k]==same[1][k]
stats={}
for k,c in report['cameras'].items():
 with Image.open(out/'images'/('EVO75-Tyrian-'+k+'.png')) as im:
  assert im.size==(c['width'],c['height']) and im.mode=='RGB'
  h=im.histogram()
  stats[k]={'size':im.size,'minmax':im.getextrema(),'maxChannelClipping':max(h[255::256])/(im.width*im.height)}
  assert stats[k]['maxChannelClipping']<.001
qa=read(work/'viewer/tested.json')
assert all(q['n']==80 for q in qa.values()) and len(qa)==2
reopen=read(out/'check/reopen.json')['EVO75-Tyrian']
assert reopen['keys']==80 and reopen['cameras']==9
results=dict(official=entry,original=sha(old),preview=sha(p),geometryAndTexturePayloadUnchanged=True,onlyChangedMaterials=changes,existingCamerasMatched=list(original['cameras']),renderStats=stats,offline=qa,reopen=reopen)
(out/'check/audit.json').write_text(json.dumps(results,indent=2),'utf8')
print('OK',list(changes),len(stats),reopen,max(r['maxChannelClipping'] for r in stats.values()))
