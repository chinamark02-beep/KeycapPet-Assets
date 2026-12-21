"""Match owner library legends to the 100 physical switches. Reuse exact scheme and row profiles for the Strawberry Pink case."""
from pathlib import Path
import json, hashlib, sys, shutil, tempfile
here=Path(__file__).resolve().parent
repo=here.parents[4]
sys.path.insert(0,str(repo/'tools/keycaps'))
import build,verify
load=lambda p:json.loads(p.read_text('utf8'))
dump=lambda p,a:p.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n','utf8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
library=repo/'library/keycaps'
board=load(here.parent/'studio/layout.json')['keys']
kits={'yakeylt':'TUT-Yakeylt','cream':'TUT-Yakeylt'}
for key in sys.argv[1:]:
    if key not in ('--check',*kits): raise ValueError(key)
dest=here/'assembled'
dest.mkdir(exist_ok=True)
resvg=repo/'vendor/resvg/resvg.exe'
mapping={}; receipts={}
for short,folder in kits.items():
    if (set(sys.argv[1:]) & kits.keys()) and short not in sys.argv[1:]: continue
    directory=library/folder
    source=load(directory/'kit.json')
    keys={z['id']:z for z in source['keys']}
    src=load(directory/('qk100-yakeylt.json' if short=='yakeylt' else 'qk100-map.json'))
    for pos in board:
        picked=keys[src[pos['code']]]
        assert picked['color']==('red' if short=='yakeylt' and pos['row']==1 else 'cream'),(pos,picked)
    assert set(src)=={pos['code'] for pos in board}
    fit=mapping[short]={}; shape={}
    recipeRoot=directory/'3d'
    recipe={**load(recipeRoot/'finish.json'),'scope':'Visual PBT profile matched to the previous QK100 Mk2 studio. No clearcoat or transmission on the selected base keys.'}
    label='qk100mk2-'+short
    kit=dict(id=label,name='QK100 Mk2 · 草莓粉 · '+source['name']+(' · 红排' if short=='yakeylt' else ' · 奶油'),sourceKit=source['id'],artRoot='2d',
             palette=source['palette'],artworkCredit=source.get('artworkCredit',''),keys=[])
    for pos in board:
        code=pos['code']; capId=src[code]
        row=(4,4,3,2,1,1)[pos['row']]
        art=keys[capId]
        if art['row']!=row:
            assert code in ('Delete','End','PageUp','PageDown'), (code,art)
            shape[code]=src[{4:'F1',3:'KeyQ',2:'KeyA',1:'KeyZ'}[row]]
        cap=keys[shape.get(code,capId)]
        assert (pos['u'],pos['v'])==(art['w'],art['h'])==(cap['w'],cap['h']),(code,art)
        assert cap['row']==row and cap['shape']==art['shape'],(short,code,cap['row'],row)
        assert (cap['row']!=art['row'])==(code in shape)
        slot=dict(art=capId,shape=cap['id'],kit=source['id'],row=art['row'],fitRow=row,color=art['color'])
        fit[code]=slot
        k={**art,'section':'base','id':code,'sourceId':capId,'sourceRow':art['row'],
           'shape':cap['shape'],'row':cap['row'],'mouldSource':cap['id'],
           'x':pos['x']/build.PITCH-cap['w']/2,'y':pos['y']/build.PITCH-cap['h']/2}
        kit['keys'].append(k)
    n=len(kit['keys'])
    assert len(fit)==100 and len(set(p['art'] for p in fit.values()))==100
    assert n==100 and sum(c.startswith('Num') for c in fit)==17
    receipts[short]=dict(name=kit['name'],source=source['id'],kitSha256=sha(directory/'kit.json'),
                         mapSha256=sha(directory/('qk100-yakeylt.json' if short=='yakeylt' else 'qk100-map.json')),palette=source['palette'],
                         refs={p.name:sha(p) for p in (directory/'originals').glob('*.png')},adapted=list(shape))
    print(short,n,'selected caps',shape,flush=True)
    assert not shape, shape
    if '--check' in sys.argv: continue
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        root=Path(tmp); base=root/label; base.mkdir()
        dump(base/'kit.json',kit)
        shutil.copytree(directory/'2d',base/'2d')
        kd=build.read_kit(base/'kit.json')
        meshes=build.load_geometry([kd],recipe)
        model=dest/(label+'.glb')
        build.build_kit(model,base/'2d',kd,meshes,resvg,recipe,recipeRoot)
        report=verify.verify(model,root,resvg)
        assert report['keys']==n and report['verifiedSourcePrints']==sum(bool(a)+bool(b) for a,b,c in {(z.get('art'),z.get('frontArt'),z['color']) for z in kit['keys']})
        receipts[short].update(model=report,sha256=sha(model))
        print(report,flush=True)
    dump(dest/(short+'-sources.json'),receipts[short])
    dump(dest/(short+'-fit.json'),fit)
if '--check' not in sys.argv and all((dest/(s+'-fit.json')).exists() for s in kits):
    dump(here/'fit.json',{s:load(dest/(s+'-fit.json')) for s in kits})
    dump(here/'sources.json',{s:load(dest/(s+'-sources.json')) for s in kits})
