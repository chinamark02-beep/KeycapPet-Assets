"""Independent GLB audit. Decodes buffers, every active legend, and root transform."""
from pathlib import Path
import sys,struct,hashlib,json,io
from collections import Counter
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
out=here.parents[5]
wd=Path(sys.argv[1])
load=lambda f:json.loads(f.read_text('utf-8-sig'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def read_model(p):
    raw=p.read_bytes()
    magic,version,total,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,total,kind)==(b'glTF',2,len(raw),b'JSON')
    j=json.loads(raw[20:20+n]); data=raw[28+n:]
    assert j['buffers'][0]['byteLength']==len(data)
    def chunk(idx):
        v=j['bufferViews'][idx]
        start=v.get('byteOffset',0);end=start+v['byteLength']
        assert 0<=start<end<=len(data)
        return data[start:end]
    geom=hashlib.sha256()
    for n in j['nodes']:
        geom.update(json.dumps([n.get(t) for t in ('matrix','translation','scale','rotation','children','mesh')]).encode())
        if 'mesh' not in n:continue
        for part in j['meshes'][n['mesh']]['primitives']:
            for idx in sorted(list(part['attributes'].values())+[part['indices']]):
                acc=j['accessors'][idx];v=chunk(acc['bufferView'])
                geom.update(json.dumps(acc,sort_keys=True).encode());geom.update(v)
    for pic in j['images']:
        with Image.open(io.BytesIO(chunk(pic['bufferView']))) as im:im.verify()
    keys={n['name']:n for n in j['nodes'] if n.get('extras',{}).get('role')=='key'}
    assert len(keys)==80
    groups={};prints={};mat4=j['nodes'][-1]['matrix']
    assert abs(1000*mat4[0]-1)<1e-7
    assert abs(np.rad2deg(np.arctan2(mat4[5],mat4[9]))-8)<1e-6
    for key,node in keys.items():
        assert node['extras']['code']==key
        m=j['materials'][j['meshes'][node['mesh']]['primitives'][0]['material']]
        pbr=m['pbrMetallicRoughness']
        _,group,code=m['name'].split('/')
        if key=='Space':
            assert code=='blank' and 'baseColorFactor' in pbr
        else:
            assert code==key
            img=j['images'][j['textures'][pbr['baseColorTexture']['index']]['source']]
            im=np.array(Image.open(io.BytesIO(chunk(img['bufferView']))),dtype=np.float32)[:,:,:3]
            distance=np.linalg.norm(im-im[0,0],axis=-1)
            assert float(distance.max())>36
            mask=distance>=distance.max()/2
            assert mask.sum()>180
            prints[key]=distance/distance.max()
        groups[key]=group
    return j,groups,prints,geom.hexdigest()

def expected(slug,k):
    # Independent enumeration from the factory photos, separate from the build function.
    arrows={'ArrowUp','ArrowLeft','ArrowRight','ArrowDown'}
    mods={'Backquote','Tab','Backspace','CapsLock','ShiftLeft','ShiftRight','ControlLeft','MetaLeft','AltLeft','AltRight','Fn','Delete','Home','PageUp','PageDown'}
    if slug=='ice':
        if k in {'Escape','Enter','Space','Delete'}:return 'rose'
        return 'cream' if k in (mods-{'Backquote','Home','PageUp','PageDown','Delete'})|arrows|{'F5','F6','F7','F8'} else 'blue'
    if slug=='sage':
        if k in arrows|{'Escape','Delete','Enter'}:return 'milk'
        if k in {'Key'+s for s in 'ASDFGHJKL'}|{'Semicolon','Quote'}:return 'bud'
        return 'pear' if k in (mods-{'Backquote'})|{'Key'+s for s in 'ZXCVBNM'}|{'Space','Comma','Period','Slash'} else 'sage'
    if slug=='light':
        if k in {'Escape'}|arrows:return 'sand'
        return 'oat' if k in mods|{'Enter'} else 'porcelain'
    if slug=='gold':
        if k in arrows|{'Escape','Enter'}:return 'honey'
        return 'cocoa' if k in mods else 'porcelain'
    assert slug in ['basalt','tyrian']
    named=load(out/'KeycapPet/library/keycaps'/('EVO75-'+slug.title())/'kit.json')
    return next(q['color'] for q in named['keys'] if q['id']==k)
baseline=read_model(out/'EVO75-Studio/EVO75-Tyrian.glb')
conf=load(wd/'palette.json')
reg=load(wd/'register.json')
src=here.parents[1]/'originals'
photos=load(src/'anodized/sources.json')
report={}
for sku in conf:
    f=wd/(sku+'.glb');j,groups,prints,geom=read_model(f)
    assert len(j['nodes'])==555 and sum('mesh' in n for n in j['nodes'])==391
    assert len(prints)==79 and set(groups)==set(baseline[1])
    assert geom==baseline[-1],('geometry change',sku,geom,baseline[-1])
    # Keep the half-coverage binary result. A 50% antialiased pixel can quantize
    # to opposite sides of that threshold, e.g. 0.4964 and 0.5000 on AltRight.
    iou={}; coverage={}; variation={}; quantization={}
    for k,v in prints.items():
        u=baseline[2][k]
        x,y=u>=.5,v>=.5
        iou[k]=float(np.count_nonzero(x&y)/np.count_nonzero(x|y))
        coverage[k]=float(np.minimum(u,v).sum()/np.maximum(u,v).sum())
        variation[k]=float(abs(u-v).max())
        if iou[k]<=.98:
            dev=float(max(abs(u[x^y]-.5).max(),abs(v[x^y]-.5).max()))
            assert dev<.01, (sku,k,dev)
            quantization[k]={'binary':iou[k],'maxFromHalf':dev,'coverage':coverage[k]}
    assert min(coverage.values())>.995 and max(variation.values())<.025,(sku,min(coverage.values()),max(variation.values()))
    errors=[k for k,g in groups.items() if expected(sku,k)!=g]
    assert not errors,(sku,errors)
    doc=load(wd/(sku+'.json'))
    assert doc['fileSHA']==sha(f)
    assert doc['inputSHA']==sha(out/doc['source'])
    ref=photos['variants'][sku]
    assert ref['sha256']==sha(src/ref['file'])
    data=load(wd/(sku+'-read.json'))
    assert set(data['press'])==set(groups)
    assert all(abs(x-3.35)<1e-8 and abs(z-3.35)<1e-8 and k+'__slider'==name for k,(x,name,z) in data['press'].items())
    frames={}
    for view in ('match','areas','left','rear'):
        im=wd/(sku+'-'+view+'.png')
        with Image.open(im) as a:
            assert a.width>=950 and np.std(np.asarray(a))>5
        frames[view]=sha(im)
    report[sku]={'sha256':sha(f),'geometryAndTransformsSHA256':geom,'parts':391,'pressPairs':80,'binaryIoUMinimum':min(iou.values()),'binaryBelow98':quantization,'coverageIoUMinimum':min(coverage.values()),'maxCoverageChange':max(variation.values()),'wrongGroups':errors,'paletteCounts':dict(Counter(groups.values())),'frames':frames,'imageSource':ref['file']}
    print(sku,report[sku]['paletteCounts'],round(min(iou.values()),4),geom[:8])
metrics={k:float(np.mean(np.linalg.norm(reg[k],axis=1))) for k in ['fitPx','heldPx']}
print(metrics)
(wd/'verification.json').write_text(json.dumps({'imageRegistrationMeanError':metrics,'models':report},indent=2,ensure_ascii=False),'utf8')
