"""Sample rendered files at registered positions. Writes data only. Requires Pillow and NumPy."""
import json
import sys
from pathlib import Path
from PIL import Image
import numpy as np

DIGITS=['Digit'+x for x in '1234567890']
KEYS=DIGITS+['F3','F4','F5','F6','F7','F8','F11','Backslash','ShiftRight','PrintScreen','PageUp']

def analyze(view,image,positions):
    a=np.asarray(Image.open(image).convert('RGB'))
    scale=a.shape[1]/1680.
    assert abs(a.shape[0]-720*scale)<1
    def patch(x,y):
        r=round(3*scale)
        x,y=round(x*scale),round(y*scale)
        return np.median(a[y-r:y+r+1,x-r:x+r+1],axis=(0,1)).astype(int).tolist()
    values={k:patch(*positions[k]) for k in KEYS}
    # Sample the right half, clear of the left-aligned printed legend.
    # The projected x offsets are in 1680x720 reference pixels.
    y709=np.array([.2126,.7152,.0722])
    profiles=[]
    for k in DIGITS:
        x,y=positions[k]
        profiles.append(np.array([patch(x+dx,y) for dx in (-4,0,5,10,14)]) @ y709)
    p=np.array(profiles)
    bulk=np.percentile(a,[1,50,99,99.9],axis=(0,1))
    return dict(view=view,file=image.name,medianRGB=values,percentileRGB=bulk.round(2).tolist(),
        anyChannelAt255Ratio=float(np.mean(a.max(axis=2)==255)),
        digitProfiles=p.round(2).tolist(),digitMedianSpan=float(np.ptp(np.median(p,axis=1))))

def validate(p,q):
    # Falsification checks for a repeated per-cap pattern and a frozen light.
    span=float(np.ptp(np.median(p,axis=1)))
    delta=float(np.max(np.abs(p-q)))
    if span<4:raise ValueError('Flat or replicated digit-row reflection')
    if delta<4:raise ValueError('No response to moving the reflector')
    return dict(medianSpan=round(span,2),maxChange=round(delta,2))

def main(folder):
    cameras=json.loads((folder/'camera.json').read_text('utf-8'))
    assert cameras['top']['ortho']>0
    assert all(not cameras[v]['ortho'] and cameras[v]['fov']>0 for v in ('typing','front','left','rear'))
    pairs=[('Ancore','typing'),('Sweep','typing'),('Ancore','left'),('OldPaint','left'),('Owner','left')]
    samples=[analyze(v,folder/f'{style}-{v}.png',cameras[v]['pos']) for style,v in pairs]
    p,q=[np.array(entry['digitProfiles']) for entry in samples[:2]]
    control=validate(p,q)
    rejected=[]
    for name,args in [('repeat',(np.tile(p[0],(len(p),1)),q)),('frozen',(p,p))]:
        try:validate(*args)
        except ValueError:rejected.append(name)
    assert rejected==['repeat','frozen']
    report=dict(method='sRGB 8 bit. P01/P50/P99/P99.9 across frame. Digit crown profiles at camera.pos x + [-4,0,5,10,14], radius 3. Code-value luma, not radiance. Four codes only screen for an unchanged pattern.',samples=samples,control=control,rejected=rejected)
    (folder/'measurements.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for sample in samples:
        print(sample['file'],*[sample['medianRGB'][k] for k in ('Digit1','Digit5','Digit0','F11','Backslash','ShiftRight','PrintScreen')],sample['anyChannelAt255Ratio'])
    print(control,rejected)

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
