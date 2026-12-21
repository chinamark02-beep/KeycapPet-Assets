"""QK60 HE side hardware, millimetres along the right-hand X axis.

06-SIDE locates a hexagonal recess and a small concentric circle on each head.
05-left adds the round lead-in. Crown rise and socket depths are estimates.
The outer bores and their entrance chamfers belong to side.py.
"""
from math import cos, sin, pi

from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt
from tools_d import remove, wire, pieces, TopoDS


def _turned(h,k,profile):
    """Closed meridian. Each four-number entry contains an arc midpoint and end."""
    def point(x,r):
        return gp_Pnt(x,h+r,k)
    meridian=BRepBuilderAPI_MakeWire()
    tail=point(*profile[0])
    for item in profile[1:]+profile[:1]:
        tip=point(*item[-2:])
        if len(item)==4:
            arc=GC_MakeArcOfCircle(tail,point(*item[:2]),tip)
            edge=BRepBuilderAPI_MakeEdge(arc.Value())
        else:
            edge=BRepBuilderAPI_MakeEdge(tail,tip)
        meridian.Add(edge.Edge())
        tail=tip
    face=BRepBuilderAPI_MakeFace(meridian.Wire()).Face()
    axis=gp_Ax1(point(0,0),gp_Dir(1,0,0))
    return BRepPrimAPI_MakeRevol(face,axis).Shape()


def _hex(h,k,sections):
    # Slightly rounded vertices leave the six drive flats planar.
    loft=BRepOffsetAPI_ThruSections(True,True)
    for x,r in sections:
        profile=[(h+r*cos(i*pi/3),k+r*sin(i*pi/3),.042) for i in range(6)]
        loft.AddWire(wire(0,x,profile))
    loft.Build()
    if not loft.IsDone():
        raise ValueError("side drive loft")
    return loft.Shape()


def head(h,k,small=False):
    """Return the bright cap and the darker floor of its recessed drive."""
    if small:
        seat,top,base,outer,hex_r=144.99,146.37,145.95,1.659,.775
    else:
        seat,top,base,outer,hex_r=145.54,147.89,147.36,1.770,.853
    # Keep the counterbore clearance, base and top planes of the original stack.
    # Two short cuts at the rim meet a shallow circular crown and a narrow
    # annulus. Its inner conical wall leads down to a flat hexagonal socket.
    neck=hex_r+.107
    cap=_turned(h,k,[
        (seat,0),(seat,outer-.120),(seat+.120,outer),
        (top-.284,outer),(top-.185,outer-.099),
        (top-.131,outer-.164,top-.101,outer-.235),
        (top-.036,(outer-.235+neck)*.5,top,neck),
        (top,hex_r+.054),(top-.078,hex_r-.024),(top-.078,0)])
    pocket=_hex(h,k,[(base,hex_r-.051),(top-.155,hex_r-.051),
                     (top-.062,hex_r+.026),(top+.05,hex_r+.026)])
    body=remove(cap,pocket)
    # The extra circle on 06 is represented by a shallow turned dish with a
    # flat centre. It is backed by a continuous seat, not a through-hole.
    insert=_hex(h,k,[(base,hex_r-.064),(base+.050,hex_r-.064)])
    dish=_turned(h,k,[(base+.012,0),(base+.012,hex_r*.415),
                      (base+.10,hex_r*.415+.088),(base+.10,0)])
    floor=remove(insert,dish)
    [bright]=pieces(body)
    [dark]=pieces(floor)
    return TopoDS.Solid_s(bright),TopoDS.Solid_s(dark)
