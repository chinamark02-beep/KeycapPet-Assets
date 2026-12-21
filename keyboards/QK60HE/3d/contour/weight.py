"""Pierced weight and carrier, in the local frame of the 'base' group.
The outer case applies -5.5 degrees about X, then (0, -20.4, 0) mm.
"""
import json
import re
from pathlib import Path

from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_Transform, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.Geom import Geom_BezierCurve
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.gp import gp_Trsf, gp_Pnt, gp_Dir, gp_Ax1
from rearpanel import _subtract, _compound, _rim, _slab

# The rectified owner view and traced curves are stored in weight-lines.json.
# The triangles sit at opposite corners, with both webs sloping down to the right.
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


def _tool(curves,bevel):
    shifts = list(_offset(curves))
    tool = BRepOffsetAPI_ThruSections(True,True)
    tool.CheckCompatibility(False)
    # Cutter projects beyond each face. The plate is 2.24 mm thick, and
    # outer/inner bevels have different widths to preserve narrow metal webs.
    # A traced line marks the face edge. Recess the bore inwards instead
    # of widening the opening one more time to create the chamfer.
    for z,extra in [(-1.75,.09),(-1.66+bevel,-bevel),(.53,-bevel),(.69,.16-bevel)]:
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


def traced_edges():
    data=json.loads(Path(__file__).with_name('weight-lines.json').read_text('utf8'))
    sx,sy=data['planeOrigin']
    step=1/data['pxPerMm']
    assert [len(group['paths']) for group in data['groups']]==[2,14,2]
    for group,bevel in zip(data['groups'],(.142,.064,.142)):
        for path in group['paths']:
            yield _curves(path,step,sx+group['xOriginPx']*step,sy),bevel


def _cover():
    plate = _slab(46.21,251.64,34.85,65.98,-1.66,.58,3.65)
    plate = _rim(_rim(plate,-1.66,.26),.58,.08)
    tools = [_tool(curves,bevel) for curves,bevel in traced_edges()]
    return _subtract(plate,_compound(tools))


def _base_coords(shape):
    # Parent 'Underside survey datum' is translated and turned 180 degrees.
    # With the old extrusion's -90 degree X rotation this maps (u,v,t) to
    # (148.95-u,t,v-60.45). Leave the board transform to the exporter.
    tr = gp_Trsf()
    tr.SetValues(-1,0,0,148.95, 0,0,1,0, 0,1,0,-60.45)
    return BRepBuilderAPI_Transform(shape,tr,True).Shape()


def drop():
    # Its replacement is fused to the face and has a matching slot in the ring.
    return ["Control tab tongue at three oclock"]


def _control():
    # The annulus measures 443 px across in the 24 px/mm rectification.
    # Use radii relative to its lip to avoid parallax of the raised weight:
    # face diameter 370 px, tab width 67 px. Axial depths are appearance fits.
    x,y=273.50,26.80
    def revolve(profile):
        wire=BRepBuilderAPI_MakeWire()
        pts=[gp_Pnt(x+r,y,t) for r,t in profile]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            wire.Add(BRepBuilderAPI_MakeEdge(a,b).Edge())
        face=BRepBuilderAPI_MakeFace(wire.Wire()).Face()
        return BRepPrimAPI_MakeRevol(face,gp_Ax1(gp_Pnt(x,y,0),gp_Dir(0,0,1))).Shape()
    ring=revolve([(9.405,1.02),(9.405,-.27),(9.29,-.405),(9.07,-.405),
                  (8.055,.295),(7.94,.435),(7.94,1.02)])
    slot=_slab(x+4.2,x+9.8,y-1.52,y+1.52,-1,.94,.53)
    ring=_subtract(ring,slot)
    disc=revolve([(0,.655),(7.695,.655),(7.823,.79),(7.823,1.145),(0,1.145)])
    tongue=_slab(x+4.47,x+8.61,y-1.365,y+1.365,-.235,.875,.248,left=1.02)
    tongue=_rim(tongue,-.235,.143,bevel=False)
    disc=BRepAlgoAPI_Fuse(disc,tongue).Shape()
    return [(_base_coords(ring),"Turned and bevelled inner wall of round control pocket"),
            (_base_coords(disc),"Fine matte face of recessed circular control")]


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
    return _control()+[
        (_base_coords(cover),"Rose weight cover with pierced windows and stencil lettering"),
        (_base_coords(backing),"Mirror-polished weight behind stencil and four piercing windows"),
        (_base_coords(carrier),"Stepped rim around underside weight pocket"),
        (_base_coords(seal),"Setback reveal between weight and carrier"),
    ]
