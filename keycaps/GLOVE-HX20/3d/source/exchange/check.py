"""Verify content, dimensions, attachments and ink masks in the portable GLBs."""
from pathlib import Path
from io import BytesIO
import ast,struct,sys,json,hashlib
import numpy as np
from PIL import Image

WORK=Path('work/hx20')
ROOT=Path('outputs/KeycapPet/library/keycaps/GLOVE-HX20')
KIT=json.loads((ROOT/'kit.json').read_text('utf8'))
PARTS={p['id']:p for p in KIT['keys']}
PAL=ast.literal_eval(next(t.value for t in ast.parse((WORK/'materials.py').read_text('utf8')).body
                         if isinstance(t,ast.Assign) and t.targets[0].id=='colors'))

def srgb(x):
    a=np.asarray(x)
    return np.rint(255*np.where(a>.0031308,1.055*a**(1./2.4)-.055,12.92*a)).astype(int)

def check(tag):
    path=ROOT/f'3d/model/HX20-{tag}.glb'
    glb=path.read_bytes()
    magic,ver,size,js,typ=struct.unpack_from('<4sIII4s',glb)
    assert magic==b'glTF' and ver==2 and size==len(glb) and typ==b'JSON'
    d=json.loads(glb[20:20+js])
    b=glb[28+js:]
    assert struct.unpack_from('<I4s',glb,20+js)==(len(b),b'BIN\0')
    assert d['buffers']==[{'byteLength':len(b)}]
    def chunk(i):
        v=d['bufferViews'][i]
        off,len_=v['byteOffset'],v['byteLength']
        assert off%4==0 and off+len_<=len(b)
        return b[off:off+len_]
    def data(i):
        acc=d['accessors'][i]
        arr=np.frombuffer(chunk(acc['bufferView']),{5123:'<u2',5126:'<f4'}[acc['componentType']])
        assert np.isfinite(arr).all()
        return arr.reshape(acc['count'],-1)
    nodes=d['nodes']
    keys=d['scenes'][0]['nodes']
    assert len(keys)==80 and set(nodes[k]['name'] for k in keys)==set(KIT['layouts'][tag])
    attached=[]
    for n in nodes:
        prim=d['meshes'][n['mesh']]['primitives'][0]
        pos=data(prim['attributes']['POSITION'])
        assert data(prim['indices']).max()<len(pos)
        norm=data(prim['attributes']['NORMAL'])
        np.testing.assert_allclose(np.linalg.norm(norm,axis=1),1,atol=1e-5)
        attached.extend(n.get('children',[]))
    assert sorted(keys+attached)==list(range(len(nodes)))
    led=front=trans=printed=0
    texs=set()
    for idx in keys:
        n=nodes[idx]
        code=n['name']
        label=KIT['layouts'][tag][code]
        part=PARTS[label]
        ex=n['extras']
        assert ex['role']=='key' and ex['HX_part']==label==ex['printId']
        assert ex['u']==part['w'] and ex['sheetRow']==part['row']
        children={nodes[k]['extras']['component'] for k in n.get('children',[])}
        want={'Ruby','Mouth','Core'} if part['led'] else {'Inner','Ribs'} if part['color']=='G' else set()
        assert children==want,(children,want)
        trans+=part['color']=='G'
        led+=int(part['led'])
        m=np.array(n['matrix']).reshape(4,4).T
        np.testing.assert_allclose(np.linalg.norm(m[:3,:3],axis=0),.001,atol=1e-7)
        prim=d['meshes'][n['mesh']]['primitives'][0]
        mat=d['materials'][prim['material']]
        assert mat['name']=='HX20 | '+label
        pbr=mat['pbrMetallicRoughness']
        if not part.get('art'):
            assert part['icon']=='plain' and 'baseColorTexture' not in pbr
            np.testing.assert_allclose(pbr['baseColorFactor'],[.081,.058,.05,1],atol=1e-6)
            continue
        printed+=1
        uv=data(prim['attributes']['TEXCOORD_0'])
        assert uv.min()>-.002 and uv.max()<1.002,(code,uv.min(),uv.max())
        assert len(uv[(uv[:,1]<.5)&(uv[:,0]>.7)])>1
        tex=d['textures'][pbr['baseColorTexture']['index']]
        image=d['images'][tex['source']]
        assert image['name']==label
        texs.add(label)
        orig=np.asarray(Image.open(WORK/'mask'/(label+'.png')).getchannel('R'))
        png=np.asarray(Image.open(BytesIO(chunk(image['bufferView']))))
        assert png.shape[:2]==orig.shape
        if part['color']=='G':
            assert mat['alphaMode']=='BLEND' and png.shape[2]==4 and png[:,:,3].min()<160
        # Check every pixel against the linear mix of source ink and resin.
        split=round(.72*len(orig))
        base=np.array(PAL[part['color']])
        ink=np.array(PAL[part['ink']])
        f=np.arange(256)[:,None]/255.
        for is_front,area in [(False,slice(None,split)),(True,slice(split,None))]:
            factor=.84 if is_front and part.get('front') else 1.
            palette=srgb(base*(1-f)+f*ink*factor).astype(np.int16)
            delta=np.abs(png[area,:,:3]-palette[orig[area]])
            assert delta.max()<=1,(code,delta.max())
            if not is_front or part.get('front'):
                assert np.count_nonzero(orig[area]>128)>25
        if part.get('front'):
            front+=1
            assert len(uv[uv[:,1]>.82])>1
    assert len(texs)==len(d['images']) and printed==79
    return dict(keys=len(keys),children=len(attached),inked=printed,front=front,led=led,clearRed=trans,
                textures=len(texs),bytes=len(glb),sha256=hashlib.sha256(glb).hexdigest())

results={}
for tag in sys.argv[1:] or KIT['layouts']:
    results[tag]=check(tag)
    print(tag,results[tag],flush=True)
(WORK/'exchange/report.json').write_text(json.dumps(results,indent=2),'utf8')
