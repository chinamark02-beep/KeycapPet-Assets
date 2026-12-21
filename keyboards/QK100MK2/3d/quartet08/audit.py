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
cameras={};photoSamples={}
for ident,folder in [('bird','TUT-Flying-Bird'),('calkis','PBTFans-Calkis')]:
    metadata=report['inputs'][ident]
    for tint in ('silver','blue'):
        tag=ident+'-'+tint
        stats=report['motion'][tag]
        assert stats['travel']==stats['atRest']==stats['visible']==100
        assert stats['leftView']==rig
        views=load(here/('views-'+tag+'.json'))
        assert len(views)==8
        for image,config in views.items():
            angle=image.replace('-'+tag,'')
            matrix={k:config[k] for k in ('world','projection','rig')}
            assert matrix==cameras.setdefault(angle,matrix),image
            assert (out/('QK100'+image)).is_file()
            if not config['samples']: continue
            assert len(config['samples'])==100
            pigments={}
            for key,rgb in config['samples'].items():
                pigments.setdefault(mapping[ident][key]['color'],[]).append(rgb)
            medians={name:np.median(scores,axis=0).tolist() for name,scores in pigments.items()}
            assert max(max(rgb) for rgb in medians.values())<253
            photoSamples[image]=medians
    path=here/'assembled'/('qk100mk2-'+ident+'.glb')
    assert sha(path)==metadata['sha256']
    assert base64.b64encode(path.read_bytes()) in html
    home=repo/'library/keycaps'/folder
    assert sha(home/'kit.json')==metadata['kitSha256']
    assert sha(home/'qk100-map.json')==metadata['mapSha256']
    full=home/'3d/model'/(folder.lower()+'.glb')
    metadata['fullModelSha256']=sha(full)
    old=Model(full)
    new=Model(path)
    s0=extract(old)
    s1=extract(new)
    assert len(s0)==len(load(home/'kit.json')['keys'])
    assert len(s1)==100
    count=0
    for code,slot in mapping[ident].items():
        assert slot['row']==slot['fitRow']
        a,b=s0[slot['shape']],s1[code]
        # New UV1 seams split vertices. Compare triangle corners after indexing.
        before=old.accessor(a['indices']).reshape(-1)
        after=new.accessor(b['indices']).reshape(-1)
        for attr in ('POSITION','NORMAL','TEXCOORD_0'):
            assert np.array_equal(old.accessor(a['attributes'][attr])[before],new.accessor(b['attributes'][attr])[after]),(ident,code,attr)
        count+=1
    assert count==100
    metadata['geometryMatches']=count
    print(ident,count,'matched,',len(s0),'library')
report['cameraAndLightMatrices']=cameras
report['medianCrownSrgb']=photoSamples
photos=sorted(out.glob('QK100-*.png'))
assert len(photos)==32
assert (out/'index.html').read_bytes()==(here/'gallery.html').read_bytes()
report['files']={f.name:sha(f) for f in photos+[out/'index.html',out/'QK100.html',out/'Compare.png',out/'Compare-Left.png']}
(here/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
with ZipFile(out/'QK100-Quartet-Models.zip','w',ZIP_DEFLATED) as bundle:
    for f in sorted((here/'assembled').glob('*.glb')):
        bundle.write(f,'assembled/'+f.name)
    for name in ['sources.json','fit.json','checks.json','README.md']:
        bundle.write(here/name,name)
    bundle.write(repo/'src/three/licenses/Cherry-CAD-MIT.txt','Cherry-CAD-MIT.txt')
with ZipFile(out/'QK100-Quartet-Models.zip') as bundle:
    assert bundle.testzip() is None
