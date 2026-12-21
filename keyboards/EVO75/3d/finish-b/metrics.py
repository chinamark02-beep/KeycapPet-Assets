"""Read-only shell QA for EVO75, matching the user-selected Banana-B camera crops.

Run metrics.py DIRECTORY OUTPUT.json. DIRECTORY contains any subset of
EVO75-{ice,sage,light,gold,basalt,tyrian}-{match,left}.png. A partial folder
is evaluated only on its existing images. For rapid baseline inspection, pass
the Banana-B/sources folder as DIRECTORY. No image pixels are modified.
"""
import sys
import json
from pathlib import Path
import numpy as np
from PIL import Image

REF = Path(__file__).resolve().parents[6] / 'EVO75-Hose/Banana-B'
COLORS = 'ice sage light gold basalt tyrian'.split()
# Image-space centerlines lie on shell faces, away from seams and clearcoats.
# Along horizontal strips we progress left to right. Along either side wall
# the progression is from the number row towards the arrow / modifier keys.
LAYOUT = {
    'match': ((1320,622), {
        'top':   (196, 96, 1080, 82, 4),
        'lip':   (171, 524, 1080, 521, 4),
        'wall':  (171, 558, 1080, 555, 5),
        'right': (1248, 130, 1180, 470, 4),
    }),
    'left': ((1000,488), {
        'top':  (141,114,758,80,2.1),
        'lip':  (156,421.5,819,344,3),
        'wall': (156,445,819,365.8,4),
        'left': (84.4,170,121.3,395,1.85),
    })
}
N=21
LUMA=np.array([.2126,.7152,.0722])

def sample(path, view):
    (w,h), lines=LAYOUT[view]
    with Image.open(path) as img:
        W,H=img.size
        if abs((W/H)/(w/h)-1)>.006:
            raise ValueError(f'{path} has unexpected crop {W}x{H} for {view}')
        pix=np.asarray(img.convert('RGB'))
    out={}
    for name,(x0,y0,x1,y1,r) in lines.items():
        rx=max(1,round(W*r/w))
        ry=max(1,round(H*r/h))
        points=[]
        for t in np.linspace(0,1,N):
            x=round((x0+t*(x1-x0))*W/w)
            y=round((y0+t*(y1-y0))*H/h)
            points.append(np.median(pix[y-ry:y+ry+1,x-rx:x+rx+1],axis=(0,1)))
        out[name]=np.array(points)
    return out

def compare(current,ref):
    d=current-ref
    return {'mean_signed_RGB':d.mean(axis=0).round(2).tolist(),
            'MAE':round(float(np.abs(d).mean()),3),
            'p90':round(float(np.percentile(np.abs(d),90)),2),
            'start_mid_end_Y':np.round(current[[0,N//2,-1]]@LUMA,1).tolist()}

def fmt(x):
    return '/'.join(f'{v:+.0f}' for v in x)

def main(images, output):
    report={'reference':'EVO75-Hose/Banana-B/selected','units':'8-bit sRGB, signed as rendered minus B, equal weight per face and view instance',
            'n_per_face':N,'patch_specs':'x0,y0,x1,y1,median patch radius on declared canvas','patches':LAYOUT,'images':{}}
    prev=[]; now=[]
    for color in COLORS:
        for view in LAYOUT:
            id=f'{color}-{view}'
            ap=REF/'sources'/f'{id}.png'
            bp=REF/'selected'/f'{id}.jpeg'
            cp=images/f'EVO75-{id}.png'
            if not cp.exists():cp=images/f'{id}.png'
            if not cp.exists():continue
            A=sample(ap,view)
            B=sample(bp,view)
            C=A if cp.resolve()==ap.resolve() else sample(cp,view)
            zones={}
            for face in A:
                zones[face]={'A':compare(A[face],B[face]),'new':compare(C[face],B[face]),
                             'B_start_mid_end_Y':np.round(B[face][[0,N//2,-1]]@LUMA,1).tolist(),
                             'RGB':{'A':A[face].tolist(),'B':B[face].tolist(),'new':C[face].tolist()}}
            old,new=[round(float(np.mean([z[tag]['MAE'] for z in zones.values()])),3) for tag in ['A','new']]
            prev.append(old);now.append(new)
            report['images'][id]={'A_MAE':old,'new_MAE':new,'faces':zones}
            print(f'{id:13s} {old:4.1f}>{new:4.1f}',*(f"{n} {fmt(z['new']['mean_signed_RGB'])}" for n,z in zones.items()),
                  'wall Y '+fmt(zones['wall']['new']['start_mid_end_Y'])+' B '+fmt(zones['wall']['B_start_mid_end_Y']))
    if not now: raise SystemExit(f'No EVO75-{{finish}}-{{match,left}}.png found in {images}')
    report['A_MAE']=round(float(np.mean(prev)),3)
    report['new_MAE']=round(float(np.mean(now)),3)
    print('RGB MAE A>B %.2f | new>B %.2f | n=%d | signs = new minus B'%(report['A_MAE'],report['new_MAE'],len(now)))
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2),encoding='utf-8')

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
