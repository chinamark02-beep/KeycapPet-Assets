"""Assemble colored keys only. Run from workspace root with Python 3.10+ and numpy."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
from itertools import combinations
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'spray-white/caps'))
from fit import mounts, primitive, slots, sha, write, caps
from audit import read, material, get

work = Path('work/evo-finish-b')
target = work / 'inputs'
rules = {
    'hose': ('Monster-Rubber-Hose', {'mint', 'berry', 'sky', 'lilac', 'apricot'},
             'F1 F2 F3 F4 CapsLock Enter ShiftLeft ShiftRight ControlLeft MetaLeft AltLeft AltRight Fn'),
    'skyline': ('TUT-Skyline', {'navy', 'sky'},
                'Escape F1 F2 F3 F4 F5 F6 Backquote Digit1 Digit2 Digit3 Digit4 Digit5 Digit6 '
                'Tab KeyQ KeyW KeyE KeyR KeyT CapsLock KeyA KeyS KeyD KeyF ShiftLeft KeyZ KeyX KeyC '
                'ControlLeft MetaLeft AltLeft')
}

def attach(color, kind):
    kit, finishes, expected = rules[kind]
    stock = Path('outputs/Anodized/models') / f'EVO75-{color}.glb'
    donor = (Path('outputs/EVO75-Hose/models') / stock.name if kind == 'hose'
             else Path('outputs/BlueStudio/models/EVO75-skyline.glb'))
    asset = next((caps / kit / '3d/model').glob('*.glb'))
    a,av = read(stock)
    b,bv = read(donor)
    k,kv = read(asset)
    kit_keys = {n['name']:n for n in k['nodes'] if 'mesh' in n}
    selected = {n['name']:n for n in mounts(b) if n['extras']['finish'] in finishes}
    assert list(selected) == expected.split()
    # One shared stock profile can have both OEM and replacement caps. Keep stock
    # accessors untouched and append each donor profile's distinct UVs only once.
    d = deepcopy(a)
    views = list(av[:258])
    d['bufferViews'] = d['bufferViews'][:258]
    assert max(ac['bufferView'] for ac in d['accessors']) < 254
    for key in ('images','textures','samplers'):
        d[key] = d[key][:4]
    assert {s['index'] for m in d['materials'][:26] for s in slots(m)} == {0,1,2,3}
    geometry, textures, images = {}, {}, {}
    def add_view(source, chunks, index):
        d['bufferViews'].append(deepcopy(source['bufferViews'][index]))
        views.append(chunks[index])
        return len(views)-1
    def add_accessor(index):
        if index not in geometry:
            ac = deepcopy(b['accessors'][index])
            ac['bufferView'] = add_view(b,bv,ac['bufferView'])
            geometry[index] = len(d['accessors'])
            d['accessors'].append(ac)
        return geometry[index]
    def add_texture(change, index):
        source, chunks = (b,bv) if change else (a,av)
        if (change,index) not in textures:
            tex = deepcopy(source['textures'][index])
            image_key = (change,tex['source'])
            if image_key not in images:
                im = deepcopy(source['images'][tex['source']])
                im['bufferView'] = add_view(source,chunks,im['bufferView'])
                images[image_key] = len(d['images'])
                d['images'].append(im)
            tex['source'] = images[image_key]
            sampler = source['samplers'][tex['sampler']]
            if sampler not in d['samplers']:
                d['samplers'].append(sampler)
            tex['sampler'] = d['samplers'].index(sampler)
            textures[change,index] = len(d['textures'])
            d['textures'].append(tex)
        return textures[change,index]

    for dest in mounts(d):
        code = dest['name']
        dp = primitive(d,dest)
        prop = dp['material']
        if code in selected:
            src = selected[code]
            sp = primitive(b,src)
            assert src['matrix'] == dest['matrix']
            assert src['extras']['kit'] == kit
            assert all(src['extras'][attr] == dest['extras'][attr] for attr in ('row','profile','u','v','x','y'))
            dest['extras'] = deepcopy(src['extras'])
            dp['indices'] = add_accessor(sp['indices'])
            dp['attributes'] = {key:add_accessor(ac) for key,ac in sp['attributes'].items()}
            d['materials'][prop] = deepcopy(b['materials'][sp['material']])
        mat = d['materials'][prop]
        for slot in slots(mat):
            slot['index'] = add_texture(code in selected, slot['index'])
        for ext in mat.get('extensions',{}):
            if ext not in d['extensionsUsed']:
                d['extensionsUsed'].append(ext)
    path = target / f'EVO75-{color}-{kind}.glb'
    write(path,d,views)
    d,views = read(path)
    # Round-trip all materials, type artwork, both UV channels, triangle positions,
    # slider alignment and the untouched chassis. Compare image contents, not IDs.
    assert d['scenes'] == a['scenes'] and d['meshes'][:58] == a['meshes'][:58]
    assert d['materials'][:26] == a['materials'][:26] and views[:258] == av[:258]
    assert d['accessors'][:254] == a['accessors']
    for key in ('images','textures','samplers'):
        assert d[key][:4] == a[key][:4]
    nodes = {n['name']:n for n in d['nodes'] if 'name' in n}
    reasons, boxes, err = {}, {}, 0.
    for node, orig in zip(d['nodes'],a['nodes'],strict=True):
        if node.get('extras',{}).get('role') != 'key':
            assert node == orig
            continue
        code = node['name']
        assert node['matrix'] == orig['matrix'] == nodes[code+' / slider']['matrix'] == nodes[code+' / fixed']['matrix']
        src,buf,key = (b,bv,selected[code]) if code in selected else (a,av,orig)
        assert node['extras'] == key['extras']
        assert material(d,views,node) == material(src,buf,key)
        assert all(np.array_equal(get(d,views,node,ch),get(src,buf,key,ch)) for ch in ('POSITION','NORMAL','indices','TEXCOORD_0','TEXCOORD_1'))
        if code in selected:
            meta = node['extras']
            art = kit_keys[meta['printId']]
            assert material(d,views,node) == material(k,kv,art)
            assert meta['profile'] == art['extras']['geometry']
            assert all(np.array_equal(get(d,views,node,ch),get(k,kv,art,ch)) for ch in ('indices','TEXCOORD_0','TEXCOORD_1'))
            reasons[code] = {attr:meta[attr] for attr in ('finish','legend','printId','profile')}
        else:
            assert node == orig
        xyz = get(d,views,node,'POSITION')
        triangles = xyz[get(d,views,node,'indices')]
        stock_xyz = get(a,av,orig,'POSITION')[get(a,av,orig,'indices')]
        err = max(err,float(np.abs(triangles-stock_xyz).max()))
        xy = xyz[:,:2] + np.asarray(node['matrix'][12:14])
        boxes[code] = xy.min(axis=0),xy.max(axis=0)
    assert err < 1e-5 and len(boxes)==80 and len(reasons)==len(selected)
    gap,i,j = min((float(np.maximum(x[0]-y[1],y[0]-x[1]).max()),i,j) for ((i,x),(j,y)) in combinations(boxes.items(),2))
    assert gap>.94
    print(path, len(reasons), 'replaced',80-len(reasons),'OEM',gap,err)
    return dict(path=path.as_posix(),stock=stock.as_posix(),donor=donor.as_posix(),kit=kit,
                hashes={p.name if p==path else label:sha(p.read_bytes()) for p,label in [(path,'mixed'),(stock,'stock'),(donor,'donor'),(asset,'source')]},
                replaced=len(reasons),stockCount=80-len(reasons),tones=Counter(v['finish'] for v in reasons.values()),
                replacedKeys=reasons,stockKeys=[name for name in boxes if name not in selected],
                nearest=[i,j],minimumXYClearanceMm=gap,pairsChecked=3160,maxGeometryErrorMm=err,
                matchingSwitches=80,materialsVerified=80,unchangedChassisMaterials=26)

if __name__ == '__main__':
    target.mkdir(parents=True, exist_ok=True)
    results = {color+'-'+kind:attach(color,kind) for color,kind in [('ice','hose'),('sage','hose'),('ice','skyline')]}
    assert results['ice-hose']['replacedKeys'] == results['sage-hose']['replacedKeys']
    (work/'mixes.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')
