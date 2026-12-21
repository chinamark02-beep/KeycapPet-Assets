"""QK100 Mk2. Derive LED transfer from this assembly's geometry passes.
Usage: python led.py work/qk100/perspective/capture stock-pink [typing ...]
Coordinates are millimetres (+X right, -Y towards user, +Z up).
"""
import argparse
import json
import hashlib
import os
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

GROUPS = ('stock-pink','ancore-light','stock-blue','stock-silver','silver-supernova','silver-skyline','silver-hose')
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


def camera_matrix(camera, view):
    # Homogeneous pixel coordinates, with pixel centres at (i+.5,j+.5).
    M=np.asarray(camera['matrix'],dtype=np.float64)
    if M.shape==(2,4):
        M=np.vstack((M,[0,0,0,1]))
    if M.shape!=(3,4) or not np.isfinite(M).all() or np.linalg.matrix_rank(M)!=3:
        raise ValueError('Invalid pixel projection: '+str(M))
    if view!='top' and not M[2,:3].any():
        raise ValueError('Expected a perspective projection for '+view)
    return M


def unproject(M, pixels, z):
    # Intersect each ray with the surface at its own height. Solving for
    # x and y after eliminating clip W also handles skewed and off-axis lenses.
    u,v=pixels.T
    a,b=M[0,0]-u*M[2,0],M[0,1]-u*M[2,1]
    c,d=M[1,0]-v*M[2,0],M[1,1]-v*M[2,1]
    base=M[:,2,None]*np.asarray(z,dtype=np.float64)+M[:,3,None]
    x=u*base[2]-base[0]
    y=v*base[2]-base[1]
    det=a*d-b*c
    # A ray on the horizon cannot be assigned to a physical LED.
    valid=np.abs(det)>1e-10*(a*a+b*b+c*c+d*d)
    xy=np.full((len(pixels),2),np.nan)
    np.divide(x*d-b*y,det,out=xy[:,0],where=valid)
    np.divide(a*y-x*c,det,out=xy[:,1],where=valid)
    return xy


def static_lights(M, passes, case, keys):
    # This pass contains ONLY the visible fixed housing, plate and sockets.
    # No nearby shell metal, dot display, LCD or volume strip can be addressed.
    safe=(passes[:,:,0]>=128)&(passes[:,:,3]>=128)&(case[:,:,3]>245)
    y,x=np.where(safe)
    out=np.zeros((*case.shape[:2],3),np.uint8)
    if not len(x):return out
    dots=np.stack([x+.5,y+.5],axis=1)
    center=np.array([(k['x'],-k['y']-4.72) for k in keys])
    # Sample the closest physical address at the actual casing height.
    # Interpolate only the falloff within the well.
    radii=np.array([7.95,6.1])
    index=cKDTree(center/radii)
    # Unmix opaque black edge pixels before decoding G from the plate pass.
    z=passes[y,x,1].astype(float)*255/passes[y,x,0]/12-10
    floor=unproject(M,dots,z)
    valid=np.isfinite(floor).all(axis=1)
    y,x=y[valid],x[valid]
    distance,ids=index.query(floor[valid]/radii)
    bright=.62*np.exp(-.68*distance**2)+.28*np.exp(-1.68*distance**2)+.095
    bright*=passes[y,x,0]/255.*(passes[y,x,3]/255.)
    out[y,x,0]=(ids+1).astype(np.uint8)
    out[y,x,1]=np.rint(255*bright).astype(np.uint8)
    return out


def cap_light(key,M,geom,alpha,x,y,f,metal):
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
    dots=np.stack((x+i+.5,y+j+.5),axis=1)
    u,v=(unproject(M,dots,local_z-travel)-[key['x'],-key['y']-4.72]).T
    # Scatter around a south-facing switch. Lighter ABS catches more light
    # along the side than the dark metallic paint. No through-letter transmission.
    incident=np.exp(-.5*((u/8.55)**2+(v/7.6)**2))
    edge=np.clip((.68-nz[j,i])*3.45,0,1)
    low=np.exp(-np.maximum(0,local_z+.72)/ (3.95 if metal else 4.7))
    reflect=(.072+.225*incident) if metal else (.115+.288*incident)
    intensity=reflect*edge*(.22+.78*low)*(1+.044*travel)
    intensity=np.where(stem[j,i],.26+.37*incident,intensity)
    weight[j,i]=np.rint(255*np.nan_to_num(intensity)).astype('u1')
    return weight


def footprint(key,M,geom,alpha,x,y,f):
    # Independent alignment check. Sample opaque pixels of the rendered
    # cap, invert the actual mask height, and compare to its nominal skirt.
    region=geom[::3,::3]
    j,i=np.where((region[:,:,3]>250)&(alpha[::3,::3]>250)&(region[:,:,2]<10))
    if not len(j):return 0,0
    z=region[j,i,0].astype(float)/12-10-f*.6
    points=unproject(M,np.stack((x+3*i+.5,y+3*j+.5),axis=1),z)
    span=np.array([key['u'],key['v']])*19.05-.95
    delta=np.abs(points-[key['x'],-key['y']])
    # 2 mm accounts for antialiasing and height quantization at low angles.
    inside=(delta<=span*.5+2.).all(axis=1)
    return len(j),int(np.count_nonzero(~inside))


@lru_cache(maxsize=1)
def panel_samples():
    # Query actual CAD bounds. Sample the central area, leaving room for
    # cutouts and bevels around the module edges.
    sample=np.linspace(.25,.75,5)
    pts=[]
    for part in read(THREE/'studio/panel.json')['parts']:
        name=part['name']
        if name in ('display.lens','touch.surface','grid.cover','strip.nameplate') or name.startswith('level.'):
            x0,y0,_,x1,y1,z=part['box']
            pts.extend([x0+a*(x1-x0),y0+b*(y1-y0),z,1] for a in sample for b in sample)
    return np.asarray(pts)


def build(work,group,view,layout,keys,dest):
    source=work/group/view
    out=dest/view
    spec=read(out/'view.json')
    camera=read(source/'camera.json')
    M=camera_matrix(camera,view)
    assert (camera['width'],camera['height'])==(spec['width'],spec['height'])
    case=image(out/'case.png')
    plate=image(source/'plate.png')
    assert case.shape==plate.shape==(spec['height'],spec['width'],4)
    if camera.get('plateHeight') is not True:
        raise ValueError('Expected plate.png with world height encoded in G')
    field=static_lights(M,plate,case,keys)
    panel_count=0
    if view!='rear':
        panel=panel_samples()@M.T
        x,y=(panel[:,:2]/panel[:,2,None]).astype(int).T
        panel_count=len(panel)
        assert not np.any(field[y,x,1]),(group,view,'Light leakage into controls')
    alpha=image(out/'atlas.png')[:,:,3].copy()
    geom=image(source/'mask.png')
    assert geom.shape[:2]==alpha.shape,(geom.shape,alpha.shape)
    lookup={k['code']:k for k in keys}
    assert sorted(s['code'] for s in spec['keys'])==sorted(lookup)
    light=np.zeros_like(alpha)
    poses=0
    support=outside=0
    for item in spec['keys']:
        k=lookup[item['code']]
        assert len(item['frames']) in (0,layout['frames'])
        for f,(ax,ay,w,h,x,y) in enumerate(item['frames']):
            if not w or not h: continue
            region=np.s_[ay:ay+h,ax:ax+w]
            if w*h==1 and alpha[ay,ax]==0: continue
            light[region]=cap_light(k,M,geom[region],alpha[region],x,y,f,group=='ancore-light')
            count,miss=footprint(k,M,geom[region],alpha[region],x,y,f)
            support+=count
            outside+=miss
            poses+=1
    assert support or view=='rear',(group,view,'No visible keycap surfaces')
    assert outside<=.01*support,(group,view,'Camera/mask mismatch',outside,support)
    assert not np.any((alpha==0)&(light>0))
    assert not np.any((geom[:,:,1]<35)&(geom[:,:,2]<128)&(light>0))
    assert not np.any((plate[:,:,0]<128)&(field[:,:,1]>0))
    assert field[:,:,0].max()<=len(keys)
    write(out/'led-plate.png',field)
    write(out/'led-atlas.png',light)
    stats=dict(group=group,view=view,poses=poses,perspective=bool(M[2,:3].any()),
               plateHeight=True,footprintSamples=support,samplesOutside=outside,panelSamples=panel_count,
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
    cli.add_argument('--builds',type=Path,help='Staged builds (defaults to sibling of capture)')
    opts=cli.parse_args()
    src=(opts.builds or opts.work.parent/'builds')/opts.group
    if src.resolve().parent==(THREE/'builds').resolve():
        cli.error('Use a staging folder to preserve existing assets')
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
