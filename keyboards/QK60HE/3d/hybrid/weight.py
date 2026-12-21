"""Pierced weight and carrier, in the local frame of the 'base' group.
The outer case applies -5.5 degrees about X, then (0, -20.4, 0) mm.
"""
import json
import re
from pathlib import Path

from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_Transform
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.Geom import Geom_BezierCurve
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.gp import gp_Trsf, gp_Pnt
from rearpanel import _subtract, _compound, _rim, _slab

MODEL = Path(__file__).resolve().parent.parent / "model"
# Clockwise photo rectification: the four outside plate corners in the
# 1720 x 820 owner base crop are (278,294),(1393,271),(1393,454),(283,458).
# The diagonal webs slope the same way. The outer triangles sit opposite
# corners, lower left and upper right, when the board is viewed from below.
WINDOWS = [
    "M50.82 45.51 Q50.82 44.05 51.91 45.12 L65.08 58.06 Q66.40 59.56 64.51 59.56 L52.02 59.56 Q50.82 59.56 50.82 58.40 Z",
    "M57.43 42.63 Q56.13 41.26 58.08 41.26 L83.97 41.26 Q85.11 41.26 85.11 42.48 L85.11 58.45 Q85.11 59.64 83.95 59.64 L74.18 59.64 Q73.37 59.64 72.66 58.96 Z",
    "M213.09 42.34 Q213.09 41.18 214.34 41.18 L223.86 41.18 Q224.75 41.18 225.42 41.86 L241.1 58.01 Q242.36 59.62 240.33 59.62 L214.28 59.62 Q213.09 59.62 213.09 58.39 Z",
    "M232.74 42.73 Q231.44 41.12 233.53 41.12 L245.97 41.12 Q247.09 41.12 247.09 42.28 L247.09 55.02 Q247.09 56.92 245.67 55.56 Z",
]


def _curves(path,scale,dx,dy):
    # Preserve quadratic and cubic control points. No line tessellation or
    # font substitution during conversion to OCCT curves.
    seq = iter(re.findall(r'[MLQCZ]|-?(?:\d+(?:\.\d*)?|\.\d+)',path))
    def point():
        return complex(dx+scale*float(next(seq)),dy+scale*float(next(seq)))
    assert next(seq)=='M'
    p = first = point()
    curves = []
    for op in seq:
        if op=='Z':
            if abs(first-p)>1e-7:
                curves.append([p,first])
            break
        controls = [p]+[point() for _ in range({'L':1,'Q':2,'C':3}[op])]
        curves.append(controls)
        p = controls[-1]
    return curves


def _offset(curves):
    # Intersect the two local tangent offsets at each corner. The ruled
    # bevel follows the original curve order even on the narrow stencil bridges.
    area = sum((c[0].conjugate()*c[-1]).imag for c in curves)
    side = -1j if area>0 else 1j
    def direction(z):
        return z/abs(z)
    shifts=[]
    for i,c in enumerate(curves):
        prior=curves[i-1]
        a,b=direction(prior[-1]-prior[-2]),direction(c[1]-c[0])
        shifts.append(side*(a+b)/max(.42,1+(a.conjugate()*b).real))
    for i,c in enumerate(curves):
        start,end=shifts[i],shifts[(i+1)%len(shifts)]
        yield [start+(end-start)*k/(len(c)-1) for k in range(len(c))]


def _tool(path,bevel,scale=1,dx=0,dy=0):
    curves = _curves(path,scale,dx,dy)
    shifts = list(_offset(curves))
    tool = BRepOffsetAPI_ThruSections(True,True)
    tool.CheckCompatibility(False)
    # Cutter projects beyond each face. The plate is 2.24 mm thick, and
    # outer/inner bevels have different widths to preserve narrow metal webs.
    for z,extra in [(-1.75,bevel+.09),(-1.66+bevel,0),(.53,0),(.69,.16)]:
        wire = BRepBuilderAPI_MakeWire()
        for controls,normals in zip(curves,shifts):
            pts = [p+extra*n for p,n in zip(controls,normals)]
            xyz = [gp_Pnt(p.real,p.imag,z) for p in pts]
            if len(pts)==2:
                edge = BRepBuilderAPI_MakeEdge(*xyz).Edge()
            else:
                poles = TColgp_Array1OfPnt(1,len(pts))
                for k,p in enumerate(xyz,1):
                    poles.SetValue(k,p)
                edge = BRepBuilderAPI_MakeEdge(Geom_BezierCurve(poles)).Edge()
            wire.Add(edge)
        tool.AddWire(wire.Wire())
    tool.Build()
    if not tool.IsDone():
        raise ValueError('Cannot loft weight cutter')
    return tool.Shape()


def _cover():
    plate = _slab(46.21,251.64,34.85,65.98,-1.66,.58,3.65)
    plate = _rim(_rim(plate,-1.66,.26),.58,.08)
    logo = json.loads((MODEL/'weight-stencil.json').read_text(encoding='utf8'))
    assert len(logo)==14
    tools = [_tool(p,.185) for p in WINDOWS]
    tools += [_tool(p,.092,.0995,82.20,33.14) for p in logo]
    return _subtract(plate,_compound(tools))


def _base_coords(shape):
    # Parent 'Underside survey datum' is translated and turned 180 degrees.
    # With the old extrusion's -90 degree X rotation this maps (u,v,t) to
    # (148.95-u,t,v-60.45). Leave the board transform to the exporter.
    tr = gp_Trsf()
    tr.SetValues(-1,0,0,148.95, 0,0,1,0, 0,1,0,-60.45)
    return BRepBuilderAPI_Transform(shape,tr,True).Shape()


def parts():
    cover = _cover()
    backing = _slab(46.40,251.50,35.0,65.9,.84,1.46,3.40)
    backing = _rim(backing,.84,.12)
    carrier = _slab(43.11,254.74,32.78,68.40,-1.139,-.085,5.72)
    carrier = _subtract(carrier,_slab(45.85,252.00,34.49,66.34,-2,.8,4.01))
    carrier = _rim(carrier,-1.139,.34)
    seal = _slab(45.87,251.98,34.51,66.32,-.84,-.09,3.99)
    seal = _subtract(seal,_slab(46.14,251.71,34.78,66.05,-2,.8,3.72))
    seal = _rim(seal,-.84,.045)
    return [
        (_base_coords(cover),"Rose weight cover with pierced windows and stencil lettering"),
        (_base_coords(backing),"Mirror-polished weight behind stencil and four piercing windows"),
        (_base_coords(carrier),"Stepped rim around underside weight pocket"),
        (_base_coords(seal),"Setback reveal between weight and carrier"),
    ]
