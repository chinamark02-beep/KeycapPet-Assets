"""Cross-check the published browser assets against the source kits and motion report."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys, json, base64, hashlib
import numpy as np
here=Path(__file__).resolve().parent
repo=here.parents[4]
sys.path.insert(0,str(repo/'tools/keycaps'))
from verify import Model
work,out=map(Path,sys.argv[1:3])
load=lambda p:json.loads(p.read_text('utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mapping=load(here/'fit.json')
rig=load(repo/'src/three/left-view.json')
report=dict(leftCameraDegrees=rig,inputs=load(here/'sources.json'),motion=load(work/'interaction.json'))
html=(out/'QK100.html').read_bytes()
def extract(model):
    d=model.doc
    return {n['name']:d['meshes'][n['mesh']]['primitives'][0] for n in d['nodes'] if 'mesh' in n}
for ident,folder in [('admin','Admin'),('hard','Hardcourt'),('taro-a','Taro'),('taro-b','Taro')]:
    metadata=report['inputs'][ident]
    stats=report['motion'][ident]
    assert stats['travel']==stats['atRest']==stats['visible']==100
    assert stats.get('originalPad',0)==metadata['stockPad']
    path=here/'assembled'/('qk100mk2-'+ident+'.glb')
    assert sha(path)==metadata['sha256']
    assert base64.b64encode(path.read_bytes()) in html
    home=repo/'library/keycaps'/('TUT-'+folder)
    assert sha(home/'kit.json')==metadata['kitSha256']
    old=Model(home/'3d/model'/('tut-'+folder.lower()+'.glb'))
    new=Model(path)
    s0=extract(old)
    s1=extract(new)
    count=0
    for code,slot in mapping[ident].items():
        if slot['kit']=='stock-silver':
            assert code.startswith('Num') and code not in s1
            continue
        a,b=s0[slot['shape']],s1[code]
        # New UV1 seams split vertices. Compare triangle corners after indexing.
        before=old.accessor(a['indices']).reshape(-1)
        after=new.accessor(b['indices']).reshape(-1)
        for attr in ('POSITION','NORMAL','TEXCOORD_0'):
            assert np.array_equal(old.accessor(a['attributes'][attr])[before],new.accessor(b['attributes'][attr])[after]),(ident,code,attr)
        count+=1
    assert count+metadata['stockPad']==100
    metadata['geometryMatches']=count
    print(ident,count,'matched',metadata['stockPad'],'original')
photos=sorted(out.glob('QK100-*.png'))
assert len(photos)==35
assert (out/'index.html').read_bytes()==(here/'gallery.html').read_bytes()
report['files']={f.name:sha(f) for f in photos+[out/'index.html',out/'QK100.html',out/'Compare.png',out/'Compare-Left.png']}
(here/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
with ZipFile(out/'QK100-Trio-Models.zip','w',ZIP_DEFLATED) as bundle:
    for f in sorted((here/'assembled').glob('*.glb')):
        bundle.write(f,'assembled/'+f.name)
    for name in ['sources.json','fit.json','checks.json','README.md']:
        bundle.write(here/name,name)
    bundle.write(repo/'src/three/licenses/Cherry-CAD-MIT.txt','Cherry-CAD-MIT.txt')
with ZipFile(out/'QK100-Trio-Models.zip') as bundle:
    assert bundle.testzip() is None
