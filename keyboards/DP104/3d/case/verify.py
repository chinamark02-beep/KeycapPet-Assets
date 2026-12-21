"""Read the shipped binary independently, before accepting the colour contact sheets."""
from pathlib import Path
import sys, json, hashlib, struct
import numpy as np
import cv2

here=Path(__file__).resolve().parent
probes=Path(sys.argv[1]).resolve()
models=Path(sys.argv[2]).resolve()
read=lambda f:json.loads(f.read_text('utf-8-sig'))
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
cfg=read(here.parent/'layout.json')
expected=read(here/'mesh-audit.json')
sources=here.parent.parent/'originals'
assert digest(here/'index.js')==expected['js']
assert digest(here/'markings.js')==expected['marks']
assert digest(here.parent/'layout.json')==expected['layout']
report={'source':{f:digest(sources/f) for f in ('s14.jpg','s3.jpg','s18.jpg','s22.jpg','16.png','17.png','05.png')},
        'meshAudit':digest(here/'mesh-audit.json'),'series':{}}
def leaks(f):
    img=cv2.imdecode(np.frombuffer(f.read_bytes(),np.uint8),1)
    mask=(img==np.array([236,231,229])).all(2).astype('uint8')
    _,_,stats,_=cv2.connectedComponentsWithStats(mask,connectivity=8)
    return int(sum(a for x,y,w,h,a in stats[1:] if x>0 and y>0 and x+w<mask.shape[1] and y+h<mask.shape[0]))

def check(color):
    f=models/(color+'.glb')
    raw=f.read_bytes()
    magic,version,total,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and version==2 and total==len(raw) and kind==b'JSON'
    g=json.loads(raw[20:20+n])
    data=raw[28+n:]
    root=g['nodes'][g['scenes'][0]['nodes'][0]]
    assert root['scale']==[.001]*3
    assert abs(2*np.arcsin(root['rotation'][0])-np.deg2rad(cfg['tilt']))<1e-6
    case=next(g['nodes'][i] for i in root['children'] if g['nodes'][i].get('name')=='DP104 • anodized case • '+color)
    hash=hashlib.sha256()
    def attr(idx):
        a=g['accessors'][idx]
        v=g['bufferViews'][a['bufferView']]
        stride={'VEC3':3,'SCALAR':1}[a['type']]
        assert 'byteStride' not in v or v['byteStride']==stride*(2 if a['componentType']==5123 else 4)
        return np.frombuffer(data,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
             offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=stride*a['count']).reshape((-1,stride))
    meshes={}
    triangles=0
    for index in case['children']:
        node=g['nodes'][index]
        assert set(node)=={'name','mesh'}
        prim=g['meshes'][node['mesh']]['primitives'][0]
        p=attr(prim['attributes']['POSITION'])
        normal=attr(prim['attributes']['NORMAL'])
        ii=attr(prim['indices']).ravel().reshape(-1,3)
        hash.update(p.tobytes())
        hash.update(ii.tobytes())
        assert len(np.unique(ii))==len(p) and ii.max()<len(p)
        assert np.isfinite(p).all() and np.isfinite(normal).all()
        assert np.max(abs(np.linalg.norm(normal,axis=1)-1))<.0001
        a,b,c=p[ii].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        assert (np.linalg.norm(cross,axis=1)>1e-7).all()
        assert ((cross*normal[ii].sum(1)).sum(1)>0).all()
        triangles+=len(ii)
        meshes[node['name'].split(' · ',1)[1]]=p
    assert hash.hexdigest()==expected['runs'][color]['geometry']
    get=lambda name:next(p for k,p in meshes.items() if name in k)
    angle=np.deg2rad(cfg['tilt'])
    worldY=lambda p:p[:,1]*np.cos(angle)-p[:,2]*np.sin(angle)
    lowest=min(worldY(p).min() for p in meshes.values())
    feet=[worldY(p).min() for k,p in meshes.items() if 'Foot' in k]
    front=-cfg['d']/2*np.sin(angle)-lowest
    assert len(feet)==4 and np.max(np.abs(np.asarray(feet)-lowest))<.0001
    assert abs(front-cfg['front'])<.0001
    window=get('10 milled')
    rects=[]
    offset=68
    for q in cfg['openings']:
        p=window[offset:offset+36,::2]
        offset+=36
        rects.append([*np.round(p.min(0),4).tolist(),*np.round(p.max(0),4).tolist()])
    # s14 top CAD frame anchors, separately registered in each direction.
    fit=np.array([(941-136.5)/437.58,(721.5-465)/138.1])
    ctr=np.array([538.75,593.25])
    projected=np.array(rects)*np.tile(fit,2)+np.tile(ctr,2)
    # Endpoints outside the display, Esc and nav cluster fit.
    holdout={1:[215,487,356,522],2:[372,487,513,522],3:[530,487,671,522],4:[679,487,785,522],5:[144,530,671,706],7:[792,530,933,706]}
    outerErrors=[]
    errors=[]
    # Compare like-for-like. The nominal aperture is inset from the top
    # edge of the 0.205 mm chamfer (index.js, top rail) on all sides.
    bottom=window[-(68+36*len(cfg['openings'])+88):]
    assert np.max(np.abs(bottom[:,1]+10.95))<.0001
    holes=bottom[68:-88,::2].reshape(len(cfg['openings']),36,2)
    points=np.c_[holes.min(axis=1),holes.max(axis=1)]
    inner=points*np.tile(fit,2)+np.tile(ctr,2)
    assert np.max(abs(inner-projected-np.array([.205,.205,-.205,-.205])*np.tile(fit,2)))<.001
    for i,meas in holdout.items():
        outerErrors.extend(abs(projected[i]-meas).tolist())
        errors.extend(abs(inner[i]-meas).tolist())
    # Shot from the back. Only X coordinates are recovered from this image.
    pitch=(943-141)/437.58
    anchor=542
    xErr=[]
    cad=cv2.imdecode(np.frombuffer((sources/'s14.jpg').read_bytes(),np.uint8),0)
    def slot(start,end):
        # In the central three rows of each slot the two outer inked edges
        # are unambiguous. Measure their midpoint, not the offset red tab.
        yy=[np.where(cad[y,start:end]<130)[0] for y in (306,307,308)]
        return float(start+np.median([(a[0]+a[-1])/2 for a in yy]))
    manual=[]
    for name,target,bias,old in [('2.4G',slot(198,228),0,212.4),('Win • Mac',slot(234,256),.94,243.3),('nickel rim',542,0,542)]:
        p=get(name)
        xErr.append(float(abs(anchor-pitch*((p[:,0].min()+p[:,0].max())*.5+bias)-target)))
        manual.append(float(abs(anchor-pitch*((p[:,0].min()+p[:,0].max())*.5+bias)-old)))
    assert max(errors)<2.2 and max(xErr)<1
    shots=probes/('review-'+color)
    fail={f.name:leaks(f) for f in sorted(shots.glob('*id.png'))}
    assert len(fail)==13 and max(fail.values())==0
    assert len(list(shots.glob('*.png')))==39
    return {'glb':hashlib.sha256(raw).hexdigest(),'caseGeometryHash':hash.hexdigest(),
            'meshCount':len(meshes),'triangleCount':triangles,'frontHeightMm':float(front),
            'footClearanceMm':[float(h-lowest) for h in feet],
            'checkPixelResiduals':{'s14KeyOpeningCount':len(holdout),'meanAbsPx':float(np.mean(errors)),
                'maximumAbsPx':float(max(errors)),'rearXErrorsPx':xErr,
                'outsideBevelVsApertureMaximumAbsPx':float(max(outerErrors)),
                'initialHandpickedRearXErrorsPx':manual},
            'enclosedBackgroundPixels':fail,
            'probeSha256':{f.name:digest(f) for f in sorted(shots.glob('*.png'))}}
for name in ('grey','silver','blue'):
    result=check(name)
    report['series'][name]=result
    print(name,result['glb'][:12],result['checkPixelResiduals'])
assert len(set(v['caseGeometryHash'] for v in report['series'].values()))==1
report['negativeControls']={}
for k in ('v4/rearid.png','v5/corner3id.png','v5/corner4id.png'):
    if (probes/k).exists():
        v=leaks(probes/k)
        report['negativeControls'][k]={'pixels':v,'sha256':digest(probes/k)}
        assert v>0
(here/'roundtrip.json').write_text(json.dumps(report,indent=2),'utf8')
