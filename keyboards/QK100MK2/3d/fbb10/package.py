"""Verify shot, print, controller and case provenance before bundling the three trial fittings."""
import hashlib, json, zipfile, shutil
from run import work,here,app,caps,dest,kits,save
load=lambda p: json.loads(p.read_text("utf-8-sig"))
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base=work/'native'
src=load(here/'sources.json')
reports={}
reference=load(here/'views-red-silver.json')
assert len(reference)==12
for code,folder in kits.items():
    d=caps/folder
    record=src[code]
    assert sha(d/'kit.json')==record['kitSha256'] and sha(d/'qk100-map.json')==record['mapSha256']
    assert record['refs']=={p.name:sha(p) for p in (d/'originals').glob('*.png')}
    assert sha(here/'assembled'/('qk100mk2-'+code+'.glb'))==record['sha256']
    assert record['model']['keys']==100
    full=load(here/(code+'-full.json'))
    assert full['verifiedSourcePrints']==len(list((d/'2d').rglob('*.svg')))
    if code=='geometry':assert full['frontPrints']==55 and record['model']['frontPrints']==44
    shots=load(here/('views-'+code+'-silver.json'))
    assert set(reference)==set(shots)
    for shot,data in shots.items():
        assert (dest/(code+shot)).is_file()
        assert all(data[tag]==reference[shot][tag] for tag in ['world','projection','rig'])
    test=load(work/(code+'-interaction.json'))[code+'-silver']
    assert test['travel']==test['atRest']==100 and test['metalness']==.92
    model=load(here/(code+'-export.json'))
    assert sha(dest/('QK100-Silver-'+code+'.glb'))==model['sha256']
    assert model['matchedKeycapMaterialMaps']==100 and model['matchedMountedBinary']
    group='silver-fbb-'+code
    runtime=load(base/'check'/group/'report.json')
    assert set(runtime['views'])=={'typing','front','top','left','rear'}
    for angle,report in runtime['views'].items():
        assert load(base/'capture'/group/angle/'camera.json')['sha256']==sha(dest/(code+'.html'))
        assert set(report['widths'])=={'640','1010'}
        assert report['widths']['640']['idleMismatch']==0
    dir=base/'packs'/('qk100mk2-fbb-'+code)
    appkit=load(dir/'keyboard.json')
    assert appkit['id']==dir.name and appkit['menu']['keycaps']==record['name'].split(' · ')[1]
    reports[code]=dict(set=full,model=model,web=test,matchedViews=len(shots),nav=record['adapted'],
                       menu=appkit['menu'],rgb=list(runtime['views']),keycapModelHash=sha(d/'3d/model'/(record['source']+'.glb')))
assert sum(r['set']['keys'] for r in reports.values())==437
assert sum(r['set']['verifiedSourcePrints'] for r in reports.values())==482
save(here/'verification.json',reports)
save(dest/'Checks.json',reports)
def pack(path,items):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as archive:
        for f,key in items:archive.write(f,str(key))
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None and len(archive.namelist())==len(set(archive.namelist()))
    print(path.name,len(items),path.stat().st_size,sha(path))
files=[(f,f.relative_to(base/'packs')) for f in sorted((base/'packs').rglob('*')) if f.is_file()]
pack(dest/'FBB-KeycapPet.zip',files)
with zipfile.ZipFile(dest/'FBB-KeycapPet.zip') as archive:
    archive.extractall(base/'test-package')
for f,name in files:assert sha(f)==sha(base/'test-package'/name)
items=[(f,'QK100-Silver/'+f.name) for f in sorted(dest.glob('*.glb'))]
for code,folder in kits.items():
    for p in sorted((caps/folder).rglob('*')):
        if p.is_file() and p.suffix.lower() in ['.svg','.glb','.md','.json','.png','.py']:
            items.append((p,p.relative_to(caps)))
for f in ('sources.json','verification.json','fit.json'):
    items.append((here/f,'QK100-Silver/'+f))
items.append((dest/'README.txt','README.txt'))
items.extend((x,'licenses/'+x.name) for x in (app/'src/three/licenses').glob('*.txt'))
assert len([1 for i,n in items if i.suffix=='.glb'])==6
pack(dest/'FBB-Models.zip',items)
