"""Measure HX-20 close and full reference frames in encoded sRGB. No image writes."""
from pathlib import Path
from PIL import Image
import numpy as np
import json, sys, hashlib
out = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'
def path(n): return src/f'GLOVE HX20 ({n}).png'
def digest(n): return hashlib.sha256(path(n).read_bytes()).hexdigest()
def roi(frame, xy, rect, cs):
    l,t,r,b=rect
    x0,y0=xy
    c,s=cs
    rad=1+int(np.hypot(max(abs(l),abs(r)),max(abs(t),abs(b))))
    y,x=np.mgrid[int(y0)-rad:int(y0)+rad+1,int(x0)-rad:int(x0)+rad+1]
    u=(x-x0)*c+(y-y0)*s
    v=(y-y0)*c-(x-x0)*s
    return frame[y[(u>=l)&(u<r)&(v>=t)&(v<b)],x[(u>=l)&(u<r)&(v>=t)&(v<b)]]
def describe(a):
    if not len(a): raise ValueError("empty ROI")
    q=np.percentile(a,[10,50,90],axis=0).round(1).tolist()
    return dict(n=len(a),median=q[1],p10=q[0],p90=q[2])
def samples(n):
    image=np.array(Image.open(path(n)).convert('RGB'))
    cs=(.837,.547) if n==7 else (1,0)
    measures={}
    def add(key,xy,rectangles,condition=None):
        a=np.concatenate([roi(image,xy,r,cs) for r in rectangles])
        if condition is not None: a=a[condition(a)]
        measures[key]=describe(a)
        return a
    if n==7:
        centers={'1':(991,483),'2':(1093,549),'Q':(976,619),'W':(1077,685),'A':(936,738),'S':(1034,807),'Z':(920,875),'X':(1020,938)}
        # Origin at cap's top red window, local X axis parallel to number row.
        body=[(-5,-29,6,-11)]
        wall=[(-26,13,-12,20),(12,13,26,20)]
        dots=[(-31,-75,32,-34)]
        led=[(-5,-3,6,4)]
        ledfront=[(-5,12,6,18)]
    else:
        centers={'1':(207,510),'2':(265,510),'Q':(237,568),'W':(294,568),'A':(251,625),'S':(308,625),'Z':(279,683),'X':(335,683)}
        body=[(-2,-13,3,-5)]
        wall=[(-12,7,-5,10),(6,7,13,10)]
        dots=[(-14,-35,15,-17)]
        led=[(-2,-1,3,2)]
        ledfront=[(-2,6,3,9)]
    for key,xy in centers.items():
        add(key+'.top',xy,body,lambda a: (a[:,1]<131)&(a[:,0]<157))
        add(key+'.wall',xy,wall)
        add(key+'.dots',xy,dots,lambda a: a[:,1]>185)
        add(key+'.led',xy,led)
        add(key+'.ledFront',xy,ledfront)
    for region in ['top','wall','dots','led','ledFront']:
        medians=np.array([measures[k+'.'+region]['median'] for k in centers])
        measures['alpha.'+region]=dict(n=len(centers),median=np.median(medians,0).round(1).tolist(),mean=medians.mean(0).round(1).tolist())
    # Avoid graphic, legend, bevel and hard specular pixels. Keep the transmission contrast.
    # For photo 1 the centre is (0,0) and rectangles use full-resolution image coordinates.
    other7={
        'power':((908,390),[(-33,-35,34,-28),(-33,29,34,37)],[(-27,48,28,59)]),
        'tab':((864,494),[(-51,-27,59,-11),(-51,25,59,41)],[(-49,55,52,65)]),
        'printer':((819,614),[(-68,-30,69,-18),(-68,25,69,37)],[(-52,53,62,63)]),
        'shift':((776,743),[(6,-39,91,29)],[(-79,45,80,51)]),
        'rec':((905,955),[(-28,-31,36,-9),(-28,26,36,44)],[(-23,59,36,71)]),
        'push':((665,794),[(-37,-30,39,-20),(-37,38,39,46)],[(-30,60,31,69)]),
        'drive':((769,866),[(-11,19,29,33)],[(-15,59,35,69)]),
        'space':((1142,1101),[(-79,-15,80,35)],[(-79,61,80,66)]),
        'space.highlight':((1142,1101),[(-79,-27,80,-18)],None),
        'space.near':((1142,1101),[(-79,43,80,51)],None),
    }
    other1={
        'power':((0,0),[(136,475,162,479),(135,509,162,512)],[(134,517,174,523)]),
        'tab':((0,0),[(135,534,204,543),(135,560,204,569)],[(135,574,204,580)]),
        'printer':((0,0),[(137,591,204,598),(137,619,204,628)],[(139,635,209,641)]),
        'shift':((0,0),[(181,651,230,682)],[(166,690,232,695)]),
        'rec':((0,0),[(275,708,321,716),(275,731,321,741)],[(275,748,321,753)]),
        'push':((0,0),[(139,730,181,741)],[(139,748,181,753)]),
        'drive':((0,0),[(215,728,237,735)],[(215,748,237,753)]),
        'space':((0,0),[(376,709,651,735)],[(376,746,651,752)]),
        'space.highlight':((0,0),[(376,704,651,709)],None),
        'space.near':((0,0),[(376,737,651,741)],None),
        'glove':((0,0),[(877,592,973,600),(877,620,973,628)],[(877,635,973,642)]),
    }
    for key,(xy,top,skirt) in (other7 if n==7 else other1).items():
        add(key+'.top',xy,top)
        if skirt:add(key+'.wall',xy,skirt)
    return {'file':path(n).name,'size':[image.shape[1],image.shape[0]],'samples':measures}
if __name__=='__main__':
    r={'units':'sRGB 0-255. Photo pixels under two different lighting setups. Not absolute reflectance or material parameters. P10/P90 are per channel. alpha.* are statistics over 8 key medians.','sha256':{n:digest(n) for n in (1,7,8)},'photos':{n:samples(n) for n in (7,1)}}
    r['same7and8']=r['sha256'][7]==r['sha256'][8]
    (out/'reference.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8')
    for n in (7,1):
        print('photo',n)
        for key,row in r['photos'][n]['samples'].items():
            if len(key.split('.')[0])>1:print(key,row['median'])
