"""Measure narrow transition faces on the CAD instance, with no alteration to the geometry.
False positives (small facets of a pocket) and false negatives (smooth sweeps) are possible.
The overlay indicates candidates, never the design intent of any reference stroke.
"""
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane,GeomAbs_Cone
from OCP.TopAbs import TopAbs_FACE
from itertools import combinations
from tools_d import *

def smallfaces(body):
    owners={};planes={};selected=set();curved={};length={}
    for face in pieces(body,TopAbs_FACE):
        key=hash(face)
        f=TopoDS.Face_s(face)
        sf=BRepAdaptor_Surface(f)
        if sf.GetType()==GeomAbs_Cone:
            if .43<abs(sf.Cone().SemiAngle())<1.16 and sf.LastVParameter()-sf.FirstVParameter()<1.28:
                selected.add(key)
        if sf.GetType()!=GeomAbs_Plane:
            curved[key]={hash(raw) for raw in pieces(face,TopAbs_EDGE)}
            continue
        edges=[];xyz=[]
        for raw in pieces(face,TopAbs_EDGE):
            edge=TopoDS.Edge_s(raw)
            c=BRepAdaptor_Curve(edge)
            p=c.Value(c.FirstParameter()).Coord();q=c.Value(c.LastParameter()).Coord()
            xyz.extend((p,q,c.Value((c.FirstParameter()+c.LastParameter())/2).Coord()))
            k=hash(edge);length[k]=np.linalg.norm(np.array(p)-q)
            edges.append(k);owners.setdefault(k,set()).add(key)
        planes[key]=(np.array(sf.Plane().Axis().Direction().Coord()),edges,xyz)
    for k,(n,edges,xyz) in planes.items():
        if len(xyz)<3:continue
        neighbours=[planes[j][0] for j in set.union(*(owners[edge] for edge in edges))-{k} if j in planes]
        for a,b in combinations(neighbours,2):
            if abs(a@b)>.31:continue
            f,g=abs(a@n),abs(b@n)
            if min(f,g)<.22 or abs(n@np.cross(a,b))>.025:continue
            across=a-(a@n)*n
            span=np.ptp(np.asarray(xyz)@across)/np.linalg.norm(across)
            if .038<span<.95:
                selected.add(k);break
    # Include the bounded arc patch that joins two identified straight cuts.
    for k,edges in curved.items():
        matched=[i for i in edges if length.get(i,99)<.95 and selected.intersection(owners.get(i,()))]
        if len(matched)<2:continue
        if len(edges) in (3,4):selected.add(k)
    return selected
