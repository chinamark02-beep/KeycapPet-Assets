"""Recover the front section constraints. Run from the workspace root.

Use only the slope of the actual reflected pair of line drawings. Determine
scale and translation in the board frame from the frozen photographs. The
marks here bound a visual reconstruction and do not imply machining accuracy.
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import cv2
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "survey"))
from project_mesh import marks, project, cams

def strokes(tag):
    path = Path('work/qk-hybrid/banana')/(tag+'-0.jpeg')
    im = cv2.imread(str(path), 0)
    assert im.shape == (3504,4672)
    x0 = 3720 if tag == 'RF' else 400
    # The inboard edge of the short mitre. Exclude the larger outside chamfer.
    roi = im[2460:2910,x0:x0+640]
    segment = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD).detect(roi)[0][:,0]
    selected = []
    for x,y,a,b in segment.astype('float64'):
        x += x0; a += x0
        center = (x+a)/2
        if not ((3980 < center < 4160) if tag == 'RF' else (610 < center < 805)): continue
        if abs(a-x)<100: continue
        slope = (b-y)/(a-x)
        angle = np.degrees(np.arctan(slope)) * (-1 if tag=='RF' else 1)
        if 32 < angle < 48:
            selected.append(dict(segment=[x,y+2460,a,b+2460],angle=angle))
    assert len(selected)>=3
    return dict(file=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                strokes=selected,median=float(np.median([s['angle'] for s in selected])))

def pixel_error(targets):
    return np.array([project(cams[view],xyz)-observed
        for mark,xyz in targets.items() for view,observed in marks[mark].items()])

def slot(p):
    x,y=p
    return pixel_error({'slotL':[-x,y,60.11],'slotR':[x,y,60.11]})

def duct(p):
    # Measure the end of the straight, not the furthest point of the fillet.
    x,inner,top,bottom=p
    return pixel_error({'portL_upper':[-x,top,60.11],'portR_upper':[x,top,60.11],
                        'portL_lower':[-x,bottom,60.11],'portR_lower':[x,bottom,60.11],
                        'portR_inner':[inner,bottom,60.11]})

def dogleg(p):
    x,y,z=p
    return pixel_error({'wingBreakL':[-x,y,z],'wingBreakR':[x,y,z]})

junctions = {
    1:{'owner-deck':[[3719.5,2436],[3678,2469]],
       'owner-front':[[3865,1685],[3833,1712]],
       'handheld':[[2834,2241],[2758,2256]]},
   -1:{'owner-deck':[[182,2384],[222,2420]],
       'owner-front':[[297,1679.5],[322,1706.5]]}}

def join(p):
    x,z,u,v = p
    return np.array([project(cams[view],[s*a,2.505,b])-np.asarray(uv[i])/4.096
        for s,line in junctions.items() for view,uv in line.items()
        for i,(a,b) in enumerate(((x,z),(u,v)))])

def fit(fn,guess):
    return least_squares(lambda p:fn(p).ravel(),guess).x

def main():
    drawings = {tag:strokes(tag) for tag in ('RF','LF')}
    # Give each corner equal weight, regardless of tessellation or number of
    # line fragments detected. A top view foreshortens Z by cos(5.5°).
    k=np.mean([np.tan(np.radians(d['median'])) for d in drawings.values()])/np.cos(np.radians(5.5))
    def endpoints(q):
        x,z,v=q
        return [x,z,x-(v-z)/k,v]
    corners=endpoints(fit(lambda q:join(endpoints(q)),[144.,54.,57.]))
    d = dict(source=drawings,nominalAngleDeg=np.degrees(np.arctan(k)),
        frontSlot=fit(slot,[110.,-7.3]),
        frontDuct=fit(duct,[140.,123.,-3.8,-10.6]),
        dogleg=fit(dogleg,[116.,1.45,58.3]),
        junctionAndBend=corners,observations4096=junctions)
    for key in ('frontSlot','frontDuct','dogleg','junctionAndBend'):
        d[key] = np.round(d[key],3).tolist()
    print({key:d[key] for key in list(d)[1:-1]})
    (HERE/'front-profile.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    main()
