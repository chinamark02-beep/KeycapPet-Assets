"""Assemble a fresh copy using only the first-generation EVO75 Ice Blue and the library kit."""
from pathlib import Path
import sys,shutil,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'spray-white/caps'))
import fit
dst=Path('outputs/EVO75-Ice-Hose')
fit.base=Path('outputs/BlueStudio/models/EVO75-ice.glb')
fit.out=Path('work/ice-hose/fit')
import audit
for p in (fit.out,dst/'models',dst/'check'):p.mkdir(parents=True,exist_ok=True)
raw=here.parents[1]/'originals'
src=json.loads((raw/'anodized/sources.json').read_text('utf8'))['variants']['ice']
assert fit.sha((raw/src['file']).read_bytes())==src['sha256']
fit.assemble('hose')
report=audit.verify('hose')
a,av=audit.read(fit.base)
b,bv=audit.read(fit.out/'hose.glb')
assert a['materials'][:26]==b['materials'][:26] and a['images'][:4]==b['images'][:4]
assert all(av[i]==bv[i] for i in list(range(189))+list(range(254,258)))
assert [n for n in a['nodes'] if n.get('extras',{}).get('role')!='key']==[n for n in b['nodes'] if n.get('extras',{}).get('role')!='key']
report.update(source=src,body=fit.sha(fit.base.read_bytes()),commonMaterials=26)
for src,name in [(fit.base,'Stock'),(fit.out/'hose.glb','Hose')]:
 shutil.copy2(src,dst/'models'/('EVO75-'+name+'.glb'))
shutil.copy2(fit.out/'hose.json',dst/'check/fit.json')
(dst/'check/geometry.json').write_text(json.dumps(report,indent=2),'utf8')
print(report)
