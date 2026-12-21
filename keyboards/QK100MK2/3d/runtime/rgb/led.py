"""QK100 Mk2. Derive LED transfer from this assembly's geometry passes.
Usage: python led.py work/qk100/runtime stock-pink [typing ...]
Coordinates are millimetres (+X right, -Y towards user, +Z up).
"""
import argparse
import json
import hashlib
import os
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

GROUPS = ('stock-pink','ancore-light')
VIEWS = ('top','typing','front','left','rear')
THREE = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(path.read_text('utf-8-sig'))


def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False, separators=(',',':'))+'\n',encoding='utf8')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def image(path):
    with Image.open(path) as src:
        return np.asarray(src.convert('RGBA'))


def write(path, a):
    tmp = path.with_suffix('.tmp')
    Image.fromarray(a).save(tmp, format='PNG', compress_level=4)
    os.replace(tmp,path)


def profile(keys):
    # Motion and exposure are local demo settings. There is no high-speed
    # colour recording of this unit. One full band across its 415 mm width.
    return dict(version=1,
                keys=[dict(code=k['code'],x=k['centerXmm'],
                           z=k['centerZmm']) for k in keys],
                speedMmPerSecond=810,attack=.024,hold=.057,decay=.205,
                haloRgb=[103,208,251], coreRgb=[217,248,255],rainbowWhite=.18,
                rainbow=dict(phase=.375,speed=-.3125,xCycles=1/415.05,
                             palette=[[198,55,108],[195,66,51],[198,151,37],[154,188,52],
                                      [48,193,112],[28,186,192],[44,104,198],[114,70,197],[178,64,170]]))


def plane(M):
    # Invert only the xy part of the orthographic camera. Bound the inverse
    # along nearly grazing rays to keep an 8-bit height step from exploding.
    left,s,right=np.linalg.svd(M[:,:2])
    return right.T @ np.diag(1/np.maximum(s,.045*s.max())) @ left.T


def static_lights(M, passes, case, keys):
    # This pass contains ONLY the visible fixed housing, plate and sockets.
    # No nearby shell metal, dot display, LCD or volume strip can be addressed.
    safe=(passes[:,:,0]>=128)&(passes[:,:,3]>=128)&(case[:,:,3]>245)
    y,x=np.where(safe)
    out=np.zeros((*case.shape[:2],3),np.uint8)
    if not len(x):return out
    inv=plane(M)
    dots=np.stack([x+.5,y+.5],axis=1)
    center=np.array([(k['x'],-k['y']-4.72) for k in keys])
    # Diffuse light at plate height and at the switch lip. Sample the closest
    # physical address discretely, blending only the falloff within the well.
    radii=np.array([7.95,6.1])
    index=cKDTree(center/radii)
    floor=(dots-M[:,3]+M[:,2]*7.49) @ inv.T
    led=(dots-M[:,3]+M[:,2]*3.72) @ inv.T
    db,idb=index.query(floor/radii)
    dl,idl=index.query(led/radii)
    bright=.62*np.exp(-.68*db**2)+.28*np.exp(-1.68*dl**2)+.095
    ids=np.where(db<dl+.18,idb,idl)
    bright*=passes[y,x,0]/255.*(passes[y,x,3]/255.)
    out[y,x,0]=(ids+1).astype(np.uint8)
    out[y,x,1]=np.rint(255*bright).astype(np.uint8)
    return out


def cap_light(key,M,inv,geom,alpha,x,y,f,metal):
    # R is height in key space, G encodes (1 - local normal.z), B flags
    # moving stems. Height and occlusion are from the matching pose, not
    # from a flat footprint or a brightness threshold on the cap artwork.
    nz=1.-geom[:,:,1].astype(np.float32)/110
    stem=geom[:,:,2]>127
    on=(geom[:,:,3]>0)&(alpha>0)&((nz<.68)|stem)
    j,i=np.where(on)
    weight=np.zeros_like(alpha)
    if not len(j):return weight
    local_z=geom[j,i,0].astype(np.float32)/12.-10.
    travel=f*3.6/6
    origin=M @ [key['x'],-key['y']-4.72,-travel,1]
    xy=np.stack((x+i+.5,y+j+.5),axis=1)-origin
    u,v=((xy-local_z[:,None]*M[:,2]) @ inv.T).T
    # Scatter around a south-facing switch. Lighter ABS catches more light
    # along the side than the dark metallic paint. No through-letter transmission.
    incident=np.exp(-.5*((u/8.55)**2+(v/7.6)**2))
    edge=np.clip((.68-nz[j,i])*3.45,0,1)
    low=np.exp(-np.maximum(0,local_z+.72)/ (3.95 if metal else 4.7))
    reflect=(.072+.225*incident) if metal else (.115+.288*incident)
    intensity=reflect*edge*(.22+.78*low)*(1+.044*travel)
    intensity=np.where(stem[j,i],.26+.37*incident,intensity)
    weight[j,i]=np.rint(255*intensity).astype('u1')
    return weight


def build(work,group,view,layout,keys,dest):
    source=work/group/view
    out=dest/view
    spec=read(out/'view.json')
    M=np.array(read(source/'camera.json')['matrix'],dtype=float)
    assert M.shape==(2,4) and np.isfinite(M).all(),M
    case=image(out/'case.png')
    plate=image(source/'plate.png')
    assert case.shape==plate.shape==(spec['height'],spec['width'],4)
    field=static_lights(M,plate,case,keys)
    alpha=image(out/'atlas.png')[:,:,3].copy()
    geom=image(source/'mask.png')
    assert geom.shape[:2]==alpha.shape,(geom.shape,alpha.shape)
    lookup={k['code']:k for k in keys}
    assert sorted(s['code'] for s in spec['keys'])==sorted(lookup)
    inv=plane(M)
    light=np.zeros_like(alpha)
    poses=0
    for item in spec['keys']:
        k=lookup[item['code']]
        assert len(item['frames']) in (0,layout['frames'])
        for f,(ax,ay,w,h,x,y) in enumerate(item['frames']):
            if not w or not h: continue
            region=np.s_[ay:ay+h,ax:ax+w]
            if w*h==1 and alpha[ay,ax]==0: continue
            light[region]=cap_light(k,M,inv,geom[region],alpha[region],x,y,f,group=='ancore-light')
            poses+=1
    assert not np.any((alpha==0)&(light>0))
    assert not np.any((geom[:,:,1]<35)&(geom[:,:,2]<128)&(light>0))
    assert not np.any((plate[:,:,0]<128)&(field[:,:,1]>0))
    assert field[:,:,0].max()<=len(keys)
    write(out/'led-plate.png',field)
    write(out/'led-atlas.png',light)
    stats=dict(group=group,view=view,poses=poses,
               platePixels=int((field[:,:,1]>0).sum()), movingPixels=int((light>0).sum()),
               peak=int(light.max()), frameHash={p.name:digest(p) for p in
                (source/'camera.json',source/'plate.png',source/'mask.png',out/'case.png',out/'view.json',
                 out/'atlas.png',out/'led-plate.png',out/'led-atlas.png')})
    save(source/'light.json',stats)
    print(group,view,poses,stats['platePixels'],stats['movingPixels'],stats['peak'],flush=True)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('work',type=Path)
    cli.add_argument('group',choices=GROUPS)
    cli.add_argument('views',nargs='*')
    opts=cli.parse_args()
    src=THREE/'builds'/opts.group
    layout=read(src/'layout.json')
    keys=read(THREE/'studio/layout.json')['keys']
    assert len(keys)==100 and layout['frames']==7
    assert [k['code'] for k in keys]==[t['code'] for t in layout['keys']]
    save(src/'baked/leds.json',profile(layout['keys']))
    for view in opts.views or VIEWS:
        assert view in VIEWS
        build(opts.work,opts.group,view,layout,keys,src/'baked')


if __name__=='__main__':
    main()
