"""Match owner library legends to the 100 physical switches. Never invent a Taro numpad."""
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
recipeRoot=library/'TUT-Skyline/3d'
recipe={**load(recipeRoot/'finish.json'),'scope':'Visual PBT dye-sub study. Optical values shared with the previous QK100 study. Not a determination of the commercial product material.'}
dest=here/'assembled'
dest.mkdir(exist_ok=True)
resvg=repo/'vendor/resvg/resvg.exe'
mapping={}; receipts={}
for short,folder in [('admin','Admin'),('hard','Hardcourt'),('taro-a','Taro'),('taro-b','Taro')]:
    directory=library/('TUT-'+folder)
    source=load(directory/'kit.json')
    keys={z['id']:z for z in source['keys']}
    fit=mapping[short]={}
    shape={}
    if short=='admin':
        swap=dict(End='END4',Delete='Delete4',PageUp='Pgup3',PageDown='Pgdn2',MetaRight='ContextMenu',Fn='Onefn')
    elif short=='hard':
        swap={'Fn':'Fn1'}
        shape=dict(End='F1',Delete='F1',PageUp='KeyQ',PageDown='KeyA')
    else:
        swap=dict(End='EndR4',Delete='DeleteR4',PageUp='PageUpR3',PageDown='PageDownR2',Fn='Fn1')
    label='qk100mk2-'+short
    kit=dict(id=label,name='QK100 Mk2 · '+source['name']+(' '+short[-1].upper() if folder=='Taro' else ''),sourceKit=source['id'],artRoot='2d',
             palette=source['palette'],artworkCredit=source['artworkCredit'],keys=[])
    for pos in board:
        code=pos['code']; capId=swap.get(code,code)
        row=(4,4,3,2,1,1)[pos['row']]
        if folder=='Taro':
            if code.startswith('Num'):
                fit[code]=dict(art=code,kit='stock-silver',row=row,fitRow=row)
                continue
            pref='alpha-'+short[-1]+'-'
            if capId.startswith('Arrow'): pref='mod-'
            capId=pref+capId if pref+capId in keys else 'mod-'+capId
        art=keys[capId]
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
    assert len(fit)==100 and len(set((p['kit'],p['art']) for p in fit.values()))==100
    assert n==(83 if folder=='Taro' else 100)
    receipts[short]=dict(name=kit['name'],source=source['id'],kitSha256=sha(directory/'kit.json'),stockPad=100-n,
                         refs={p.name:sha(p) for p in (directory/'originals').glob('*.png')},adapted=list(shape))
    print(short,n,'selected,',100-n,'original caps',flush=True)
    if '--check' in sys.argv: continue
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        root=Path(tmp); base=root/label; base.mkdir()
        dump(base/'kit.json',kit)
        shutil.copytree(directory/'2d/art',base/'2d/art')
        kd=build.read_kit(base/'kit.json')
        meshes=build.load_geometry([kd],recipe)
        model=dest/(label+'.glb')
        build.build_kit(model,base/'2d',kd,meshes,resvg,recipe,recipeRoot)
        report=verify.verify(model,root,resvg)
        assert report['keys']==n and report['verifiedSourcePrints']==sum(bool(z.get('art')) for z in kit['keys'])
        receipts[short].update(model=report,sha256=sha(model))
        print(report,flush=True)
dump(here/'fit.json',mapping)
dump(here/'sources.json',receipts)
