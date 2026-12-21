"""Projection checks for C using independent generated outlines (NumPy / Pillow).
Run from the workspace root after rear-lines.py, no tessellation necessary.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import json, hashlib
ROOT=Path(__file__).resolve().parent
DRAWINGS=Path("work/qk-c/ink")
def runs(values,offset):
    black,=np.where(values<160)
    return [(offset+.5*(s[0]+s[-1])) for s in np.split(black,np.flatnonzero(np.diff(black)!=1)+1) if len(s)]
def nearest(points,t):
    p=min(points,key=lambda u:abs(u-t))
    assert abs(p-t)<8,'Inspect registration'
    return p
def main():
    source=DRAWINGS/'rear.jpg'
    a=np.asarray(Image.open(source).convert('L'))
    assert a.shape==(2624,6122)
    def mid(r,u,v):
        q=runs(a[r],0)
        return (nearest(q,u)+nearest(q,v))/2
    left=mid(1275,345,430); right=mid(1275,4463,4548)
    scale=213/(right-left)
    # Use the outer, not inner, contour to measure centering.
    throat=mid(1371,5334,5661)
    plug=mid(1414,5397,5576)
    edges=runs(a[1200:1518,1299],1200)
    outer=[[nearest(edges,1245+65*i),nearest(edges,1295+65*i)] for i in range(4)]
    pitch=(np.mean(outer[-1])-np.mean(outer[0]))*scale/3
    trace=json.loads((ROOT/'rear-lines.json').read_text(encoding='utf8'))
    fit=trace['rear']['fit']
    report={'lineArtSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'screwColumnsPx':[left,right], 'grooveEdgesPx':outer,'groovePitchMm':pitch,
            'reference':'Owner camera recentered at USB-side fastener column. Reference and line drawing share a manufacturer picture, so they are not statistically independent.'}
    for key,u,prior in [('throat',throat,-125.51),('socket',plug,-125.52)]:
        line=-76.32-(u-right)*scale
        cf=fit[key]
        report[key]=dict(centerPx=u,tracingX=line,officialX=cf['officialX'],ownerX=cf['ownerX'],
                         modelB=prior,modelC=cf['modelX'],
                         refErrorB=round(abs(prior-cf['ownerX']),3),
                         refErrorC=round(abs(cf['modelX']-cf['ownerX']),3),
                         tracingVsOfficial=round(abs(line-cf['officialX']),3))
    print(json.dumps(report,indent=2))
    (Path('work/qk-c/rear')/'trace-check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    main()
