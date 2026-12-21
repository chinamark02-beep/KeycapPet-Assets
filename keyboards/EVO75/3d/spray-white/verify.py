"""Re-read the distributed GLBs, compare meshes and every cap's material against the verified fitting."""
import struct,hashlib,json,base64,re,gzip
from pathlib import Path
from collections import Counter
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[5]
dest=root/'EVO75-White'
scratch=root.parent/'work/evo-white'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack(b):
    header,ver,total,n,typ=struct.unpack_from('<4sIII4s',b)
    assert (header,ver,total,typ)==(b'glTF',2,len(b),b'JSON')
    g=json.loads(b[20:20+n])
    chunk=b[28+n:]
    assert abs(len(chunk)-g['buffers'][0]['byteLength'])<4
    vs=[chunk[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in g['bufferViews']]
    assert all(len(v)==meta['byteLength'] for v,meta in zip(vs,g['bufferViews']))
    return g,vs
catalog=read(here/'catalog.json')
res={}
ref=read(root/'BlueStudio/check/EVO75-skyline.json')['cameras']
tests=read(scratch/'viewer/tested.json')
models=dict(re.findall(r'<script id="model-([^"]+)" type="application/octet-stream">([^<]+)</script>',(dest/'Preview.html').read_text('utf-8-sig')))
assert len(models)==7
refs=[read(scratch/'capfit/verified.json'),read(scratch.parent/'blue/evo/verified.json')]
reopen=read(dest/'check/reopen.json')
for name,*_ in catalog:
    sku=name[6:]
    f=dest/'models'/(name+'.glb')
    key=name.split('-')[-1].lower()
    b=f.read_bytes()
    assert gzip.decompress(base64.b64decode(models[sku]))==b
    assert tests[sku]['n']==80 and abs(tests[sku]['stroke']-3.35)<.0001
    assert reopen[name]['keys']==80 and reopen[name]['cameras']==9
    original=(root/'BlueStudio/models/EVO75-ice.glb' if key=='stock' else root/'BlueStudio/models/EVO75-skyline.glb' if key=='skyline' else scratch/'capfit'/(key+'.glb')).read_bytes()
    report=read(here/(name+'.json'))
    assert report['model']==sha(b) and report['base']==sha(original)
    g,vs=unpack(b);a,was=unpack(original)
    assert g['accessors']==a['accessors']
    assert all(vs[x['bufferView']]==was[x['bufferView']] for x in a['accessors'])
    assert len(g['nodes'])==len(a['nodes'])
    for n,m in zip(g['nodes'],a['nodes']):
        assert {k:v for k,v in n.items() if k!='name'}=={k:v for k,v in m.items() if k!='name'}
    keys={n['name']:n for n in g['nodes'] if n.get('extras',{}).get('role')=='key'}
    assert len(keys)==80
    if key!='stock':
        baseline=refs[int(key=='skyline')][key]
        assert baseline['file']==sha(original) and baseline['materialMatches']==80 and baseline['checkedPairs']==3160
        assert a['materials'][26:]==g['materials'][26:]
        assert a['textures']==g['textures'][:len(a['textures'])]
        for im in a['images'][4:]:assert was[im['bufferView']]==vs[im['bufferView']]
    tones=Counter(g['materials'][g['meshes'][node['mesh']]['primitives'][0]['material']]['name'].split('/')[1] for node in keys.values())
    if key=='yakeylt':assert tones['red']==15 and keys['Home']['extras']['printId']=='SealRed'
    if key=='calkis':assert tones['berry']==2 and keys['Enter']['extras']['printId']=='EnterBerry' and keys['Escape']['extras']['printId']=='EscBerry'
    if key=='supernova':assert sum(n['extras']['printId'].startswith('C03') for n in keys.values())==48
    metal=g['materials'][0]['pbrMetallicRoughness']['metallicFactor']
    if key=='supernova':
        gold,gv=unpack((root/'Anodized/models/EVO75-gold.glb').read_bytes())
        assert g['materials'][:22]==gold['materials'][:22] and metal>.6
        for im in gold['images'][:4]: assert gv[im['bufferView']]==vs[im['bufferView']]
    else:
        assert metal==0 and 'normalTexture' in g['materials'][0]
    cam=read(dest/'check'/(name+'.json'))['cameras']
    for code in ['typing','left','front','top','detail']:
        assert np.allclose(cam[code]['matrix'],ref[code]['matrix'],atol=.00001)
        assert cam[code]['ortho']==0 or code=='top'
    ratios={}
    for pose in (['left','typing','top'] if key=='stock' else ['left','typing','front','top','detail']):
        pix=np.asarray(Image.open(dest/'images'/f'{name}-{pose}.png'))
        assert pix.shape[1]==2560 and pix.shape[0] in [1248,1280]
        ratios[pose]=round(float(np.mean(pix[:,:,:3].min(2)>251)),6)
        assert ratios[pose]<.01
    res[name]=dict(hash=sha(b),keys=len(keys),metallic=metal,colors=tones,clipping=ratios,viewer=tests[sku],blender=reopen[name])
    print(name,'checked',max(ratios.values()),flush=True)
(dest/'check/final.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
