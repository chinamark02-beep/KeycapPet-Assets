"""Generate verified keycap-only GLBs at the actual switch centres, using the same map as QK100.html."""
from pathlib import Path
import sys, json, shutil, tempfile
here=Path(__file__).resolve().parent
repo=here.parents[4]
sys.path.insert(0,str(repo/'tools/keycaps'))
import build, verify
load=lambda p:json.loads(p.read_text('utf8'))
write=lambda p,data:p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
layout=load(here.parent/'studio/layout.json')['keys']
mapping=load(here/'fit.json')
dest=here/'assembled'
dest.mkdir(exist_ok=True)
resvg=repo/'vendor/resvg/resvg.exe'
for slug,directory,label in [('nova','Monster-Supernova','怪物超新星 Color 03'),('skyline','TUT-Skyline','土酱天际线')]:
    home=repo/'library/keycaps'/directory
    source=load(home/'kit.json')
    pool={k['id']:k for k in source['keys']}
    recipe=load(home/'3d/finish.json')
    kit_id='qk100mk2-'+('supernova-color03' if slug=='nova' else 'skyline')
    kit=dict(id=kit_id,name='QK100 Mk2 · '+label,sourceKit=source['id'],artRoot='2d',
             palette=source['palette'],artworkCredit=source.get('artworkCredit',''),keys=[])
    for pos in layout:
        code=pos['code']
        fit=mapping[slug][code]
        ink=pool[fit['art']]
        cap=pool[fit['shape']]
        # Units are glTF metres. The viewer converts to mm, rotates about X and
        # offsets the skirt -1.1 mm relative to the plane of the upper frame.
        k={**ink,'section':'base','id':code,'sourceId':ink['id'],'sourceRow':ink['row'],
           'shape':cap['shape'],'row':cap['row'],'mouldSource':cap['id'],
           'x':pos['x']/build.PITCH-cap['w']/2,'y':pos['y']/build.PITCH-cap['h']/2}
        kit['keys'].append(k)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        folder=root/kit_id
        folder.mkdir()
        write(folder/'kit.json',kit)
        shutil.copytree(home/'2d/art',folder/'2d/art')
        doc=build.read_kit(folder/'kit.json')
        meshes=build.load_geometry([doc],recipe)
        model=dest/(kit_id+'.glb')
        build.build_kit(model,folder/'2d',doc,meshes,resvg,recipe,home/'3d')
        report=verify.verify(model,root,resvg)
        assert report['keys']==100 and report['verifiedSourcePrints']==99
        write(dest/(kit_id+'.json'),report)
        print(report)
