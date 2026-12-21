"""Landmarks in the raw, uncropped rear photo, manufacturer's dimension sheet and
the single-projection Esc tracing. No scale is inferred from AI dimensions."""
from pathlib import Path
from math import radians, tan
import numpy as np, json
ROOT=Path(__file__).resolve().parent
def measure():
    cam=json.loads((ROOT/'crosschecks.json').read_text('utf8'))['owner-rear']
    d=np.array(cam['direction']); up=np.array(cam['up']); right=np.cross(up,d)
    camera=np.array(cam['position'])
    f=1536/tan(radians(cam['fov']/2))
    def project(pt):
        delta=np.array(pt)-camera
        return [2048,1536]+f*np.array([delta@right,-delta@up])/(-delta@d)
    # Retain the same perspective, calibrating only the origin and image
    # scale at the two screw columns to separate depth-dependent parallax.
    screws=[[481,1734],[476,1853],[3135,1708],[3143,1825]]
    at=project([-76.32,-12.195,-58.305])
    opp=project([136.68,-12.195,-58.305])
    s=np.mean(screws[2:],axis=0)
    scale=(s[0]-np.mean(screws[:2],axis=0)[0])/(at[0]-opp[0])
    ports={'throat':[3770,1785,-54.16], 'socket':[3740,1805,-48.59]}
    official={'screwX':[381,1411],'throat':1660,'socket':1657}
    checks={}
    for key,(u,v,z) in ports.items():
        q=at+([u,v]-s)/scale-[2048,1536]
        vec=right*q[0]-up*q[1]-f*d
        pt=camera+vec*((z-camera[2])/vec[2])
        a,b=official['screwX']
        alt=-76.32-(official[key]-b)*213/(b-a)
        checks[key]={'ownerX':round(pt[0],3),'officialX':round(alt,3),
                     'modelX':round((pt[0]+alt)/2,2),'ownerY':round(pt[1],3)}
    # Full-width flat section endpoints followed by slot start and stop.
    # At the right end follow the first visible slope rather than the crease
    # beyond it. The transverse channel spacing is read over three pitches.
    marks={'LB-0.jpeg':[640,3810,2042,3804,603,1058,789,940],
           'LB0.png':[87,522,279,522,81,145,108,128],
           'LB1.png':[92,532,288,532,87,151,111,132],
           'owner/top.jpg':[279,1021,606,1021,1034,1139,1080,1115]}
    normalized={}
    for key,(l,r,a,b,t,d,v,w) in marks.items():
        normalized[key]=[round((r-a)*61.38/(r-l),3),round((r-b)*61.38/(r-l),3),
                         round((w-v)*9.27/((d-t)*3),3),round((v-t)*9.27/(d-t),3)]
    vals=np.asarray(list(normalized.values()))
    return {'rear':dict(photo='owner/rear.jpg',screwsXY=screws,portXYZpx_px_mm=ports,
                factory='au26.raw',factoryPx=official,fit=checks,
                comment='The two angle views ask-07 and ask-15 confirm three separate boundaries. Depth remains inferred.'),
            'badge':dict(marksPx=marks, normalizedRunInsetPitchOffsetMm=normalized,
                # Only use line art after the 3 original projections agree on length.
                run=round(np.median(vals[:,0]),2),pitch=round(np.median(vals[:,2]),2),
                offset=round(np.median(vals[:,3]),2),
                comment='Slot depth and wall chamfer are model assumptions. Tiny visible clearance at the sloped termination is limited by sampling.')}
if __name__=='__main__':
    result=measure()
    print(result)
    (ROOT/'rear-lines.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
