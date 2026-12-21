"""Check the E underside topology and the planar break bands after tessellation."""
from pathlib import Path
import json
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepGProp import BRepGProp
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GeomAbs import GeomAbs_Plane,GeomAbs_Cone
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
import make, floor

def inclined(s):
    flat,conic,area=0,0,0
    for face in make.pieces(s,TopAbs_FACE):
        surface=BRepAdaptor_Surface(TopoDS.Face_s(face))
        if surface.GetType()==GeomAbs_Plane and abs(abs(surface.Plane().Axis().Direction().Z())-2**-.5)<1.e-7:
            props=GProp_GProps()
            BRepGProp.SurfaceProperties_s(face,props)
            area+=props.Mass()
            flat+=1
        if surface.GetType()==GeomAbs_Cone and abs(abs(surface.Cone().SemiAngle())-np.pi/4)<1.e-7:
            conic+=1
    return dict(planes45=flat,cone_patches45=conic,plane_area_mm2=round(area,4))

def verify(parts):
    data={}
    for name,_,s in parts:
        valid=BRepCheck_Analyzer(s).IsValid()
        _,tris,wrong=make.triangulate(name,s)
        data[name]=dict(valid=valid,triangles=tris,inverted=wrong,volume_mm3=round(make.vol(s),5),**inclined(s))
        print(name,data[name])
    collisions=[]
    pairs=0
    for i,(name,_,s) in enumerate(parts):
        b=make.extent(s)
        for label,_,t in parts[:i]:
            c=make.extent(t)
            if min(np.minimum(b[3:],c[3:])-np.maximum(b[:3],c[:3]))<=1e-6: continue
            pairs+=1
            common=BRepAlgoAPI_Common(s,t)
            if not common.IsDone():raise ValueError(f'common failed {name} {label}')
            volume=abs(make.vol(common.Shape()))
            if volume>1.e-6:collisions.append([name,label,volume])
    totals={k:round(sum(x[k] for x in data.values()),4) for k in ['planes45','cone_patches45','plane_area_mm2','triangles','inverted','volume_mm3']}
    result=dict(invalid=[k for k,v in data.items() if not v['valid']],pairs=len(parts)*(len(parts)-1)//2,exact_intersections=pairs,collisions_mm3=collisions,**totals)
    print(result)
    return dict(summary=result,parts=data)

def lip_samples(s,restrict=False):
    """Compare the finished Z1.15 opening boundaries with the unoffset 02 wires."""
    samples=[]
    for edge in make.pieces(s,TopAbs_EDGE):
        curve=BRepAdaptor_Curve(TopoDS.Edge_s(edge))
        a,b=curve.FirstParameter(),curve.LastParameter()
        points=[curve.Value(a+(b-a)*i/4) for i in range(5)]
        if restrict and any(abs(p.Z()-1.15)>1.e-6 or abs(p.X())>100 or
                            p.Y()<-2 or p.Y()>22 for p in points):continue
        samples.extend((p.X(),p.Y()) for p in points)
    return np.unique(np.asarray(samples),axis=0)

def lip_test(parts):
    s=next(s for name,_,s in parts if name=='floor_lettered_weight')
    measured=lip_samples(s,True)
    traces=json.loads(floor.OUTLINE.read_text(encoding='utf8'))['contours_mm']
    target=[floor._wire(p,'trace',1.15) for p in traces]
    target.extend(floor._wire(p,.95,1.15) for p in floor.weight_windows())
    original=np.unique(np.vstack([lip_samples(w) for w in target]),axis=0)
    def nearest(a,b):
        return float(max(np.sqrt(((p[:,None,:]-b)**2).sum(-1).min(1).max())
                         for p in np.array_split(a,32)))
    err=max(nearest(measured,original),nearest(original,measured))
    return dict(loops=len(target),trace_samples=len(original),cad_samples=len(measured),
                max_bidirectional_sample_error_mm=err)

if __name__=='__main__':
    parts=floor.build()
    report=verify(parts)
    report['lip_test']=lip_test(parts)
    print(report['lip_test'])
    assert report['lip_test']['max_bidirectional_sample_error_mm']<1.e-5
    Path(__file__).with_name('floor_check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    summary=report['summary']
    assert not any(summary[k] for k in ['invalid','collisions_mm3','inverted'])

    assert summary['planes45']>0 and summary['cone_patches45']>0 and len(parts)==25
