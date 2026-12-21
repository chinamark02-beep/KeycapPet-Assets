"""Rear escutcheon, connector recess and socket. Local plate coordinates in mm.

Compare originals/owner/rear.jpg with colorways/ask-07, ask-14, ask-15.jpg.
The screw axes and the rear bridge aperture are registration datums. Widths are
estimated from the principal photograph. Axial depths are inferred from the two
silver obliques and should not be used for production machining.
"""
import json
from pathlib import Path
from math import cos, sin, pi, sqrt

from OCP.BRep import BRep_Builder
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace,
                               BRepBuilderAPI_MakeWire)
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer, BRepFilletAPI_MakeFillet
from OCP.BRepPrimAPI import (BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder,
                             BRepPrimAPI_MakePrism, BRepPrimAPI_MakeRevol)
from OCP.GC import GC_MakeArcOfCircle
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pnt, gp_Vec

PORT = json.loads(Path(__file__).with_name("rear-lines.json").read_text("utf8"))["rear"]["fit"]
FACE = -58.63
SEAT = -56.91
SHOULDER = -54.16
GASKET = -48.59
SCREWS = [(x,y) for x in (-76.32,136.68) for y in (-16.86,-7.53)]


def _compound(solids):
    builder, group = BRep_Builder(), TopoDS_Compound()
    builder.MakeCompound(group)
    for part in solids:
        builder.Add(group, part)
    return group


def _subtract(obj, tool):
    op = BRepAlgoAPI_Cut(obj, tool)
    if not op.IsDone():
        raise RuntimeError("Rear panel cutter failed")
    return op.Shape()


def _edgework(body, width, choose, bevel=False):
    op = (BRepFilletAPI_MakeChamfer if bevel else BRepFilletAPI_MakeFillet)(body)
    it = TopExp_Explorer(body, TopAbs_EDGE)
    while it.More():
        edge = TopoDS.Edge_s(it.Current())
        curve = BRepAdaptor_Curve(edge)
        a, b = curve.FirstParameter(), curve.LastParameter()
        p,q,m = (curve.Value(t) for t in (a,b,(a+b)/2))
        if choose(p,q,m) and not op.Contour(edge):
            op.Add(width, edge)
        it.Next()
    if not op.NbContours():
        raise ValueError("Missing cutter contour")
    op.Build()
    if not op.IsDone():
        raise RuntimeError("Rear panel edge finish failed")
    return op.Shape()


def _rim(obj, at, amount, choose=lambda p:True, bevel=True):
    return _edgework(obj, amount, lambda a,b,m:
                     max(abs(p.Z()-at) for p in (a,b,m))<1e-5 and choose(m), bevel)


def _slab(x0,x1,y0,y1,z0,z1,radius,left=None):
    base = BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0), gp_Pnt(x1,y1,z1)).Shape()
    def long(a,b):
        return abs(a.Z()-b.Z()) > .999*(z1-z0)
    if left is None:
        return _edgework(base,radius,lambda a,b,m:long(a,b))
    base = _edgework(base,radius,lambda a,b,m:long(a,b) and m.X()>x1-.001)
    return _edgework(base,left,lambda a,b,m:long(a,b) and m.X()<x0+.001)


def _round(x,y,z,end,r):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,end-z).Shape()


def _arc(wire,a,b,c):
    wire.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(a,b,c).Value()).Edge())


def _flute(y):
    # Sweep a spherical cutter along X. A single revolution leaves a closed,
    # continuous floor, even at the two pole tips of the hemispheres.
    a,b = -69.82, 129.88
    r = 1.11
    d = r/sqrt(2)
    z = FACE-.235
    def p(x,h):
        return gp_Pnt(x,y+h,z)
    w = BRepBuilderAPI_MakeWire()
    _arc(w,p(a-r,0),p(a-d,d),p(a,r))
    w.Add(BRepBuilderAPI_MakeEdge(p(a,r),p(b,r)).Edge())
    _arc(w,p(b,r),p(b+d,d),p(b+r,0))
    w.Add(BRepBuilderAPI_MakeEdge(p(b+r,0),p(a-r,0)).Edge())
    profile = BRepBuilderAPI_MakeFace(w.Wire()).Face()
    return BRepPrimAPI_MakeRevol(profile,gp_Ax1(p(a,0),gp_Dir(1,0,0))).Shape()


def _driver(x,y,z,depth,angle):
    # Twelve circular arcs meet at the tangencies between lobe and valley.
    step = pi/6
    major,minor,tip = .88,.62,.17
    c = major-tip
    root = (c*c+minor*minor-2*c*minor*cos(step)-tip*tip)/(2*(c*cos(step)+tip-minor))
    def point(theta,r):
        return gp_Pnt(x+cos(theta)*r,y+sin(theta)*r,z)
    def joint(theta,sign):
        a,b = point(theta,c),point(theta+sign*step,minor+root)
        f = tip/(tip+root)
        return gp_Pnt(a.X()*(1-f)+b.X()*f,a.Y()*(1-f)+b.Y()*f,z)
    wire = BRepBuilderAPI_MakeWire()
    for k in range(6):
        theta = angle+2*k*step
        _arc(wire,joint(theta,-1),point(theta,major),joint(theta,1))
        _arc(wire,joint(theta,1),point(theta+step,minor),joint(theta+2*step,-1))
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wire.Wire()).Face(),
                                gp_Vec(0,0,depth)).Shape()


def _rear_strip():
    # The exposed strip shares the 286.08 x 15.15 opening with the short land.
    # Fit the rolled outer corner but leave a fine, straight joint at the land.
    panel = _slab(-82.38,142.76,-19.49,-4.91,FACE,SEAT,2.07,left=.22)
    panel = _rim(panel,FACE,.09)
    panel = _subtract(panel,_compound(_flute(y) for y in (-17.12,-13.84,-10.56,-7.28)))
    panel = _rim(panel,FACE,.11,lambda p: -72<p.X()<132 and -18.5<p.Y()<-6)
    bores = [_round(x,y,FACE-.3,FACE+1.33,1.955) for x,y in SCREWS]
    panel = _subtract(panel,_compound(bores))
    panel = _rim(panel,FACE,.20,lambda p:
                 any((p.X()-x)**2+(p.Y()-y)**2<4 for x,y in SCREWS))
    screws,cores = [],[]
    for i,(x,y) in enumerate(SCREWS):
        head = _rim(_round(x,y,FACE+.325,FACE+1.11,1.63),FACE+.325,.143,bevel=False)
        drive = _driver(x,y,FACE+.15,1.10,(i*.62+.19)%1.047)
        head = _subtract(head,drive)
        head = _rim(head,FACE+.325,.055,lambda p:(p.X()-x)**2+(p.Y()-y)**2<1.05)
        screws.append(head)
        # The dark recessed washer is visible through the drive and around the head.
        cores.append(_round(x,y,FACE+1.11,FACE+1.33,1.95))
    return [
        (panel,"Shell-matched rear insert with four ball-milled seat apertures"),
        (_compound(screws),"Slightly sunk nickel screw with six-lobe drive"),
        (_compound(cores),"Dark socket drive floor"),
    ]


def _usb():
    # Both silver angles show one uninterrupted shoulder running under the
    # bridge. The large pocket breaks out at the left edge, without an extra rim.
    land_z = FACE+.10
    land = _slab(-142.74,-82.49,-19.49,-4.91,land_z,SHOULDER+1.10,.23,left=2.02)
    land = _rim(land,land_z,.073)
    # The wide socket has no raised lip in ask-07. Its upper, lower and outer
    # walls continue behind the bridge immediately inside its rear surface.
    overlap = _slab(-143.53,-82.55,-20.08,-4.28,-57.15,SHOULDER+.46,.12,left=2.23)
    land = BRepAlgoAPI_Fuse(land,overlap).Shape()
    wide = _slab(-142.88,-110.94,-19.62,-4.79,FACE-1,SHOULDER,1.72)
    wide = _rim(wide,SHOULDER,.26,bevel=False)
    land = _subtract(land,wide)
    # Only the long vertical shoulder, not a raised rectangular collar.
    land = _rim(land,land_z,.094,lambda p:p.X() < -109 and -17<p.Y()<-8)
    # On the owner's view the socket centre sits ~0.34 screw pitches below
    # the screw midpoint, after allowing for the camera roll and recess depth.
    # In the official rear view and on the user's pink board the mouth of
    # the funnel is off-centre with respect to the connector itself.
    cx = PORT['throat']['modelX']
    socket = _slab(cx-9.21,cx+9.40,-19.95,-7.45,SHOULDER+1.10,GASKET,3.50)
    throat = _slab(cx-8,cx+8,-18.85,-8.97,SHOULDER-1,GASKET+1,2.87)
    land = _subtract(land,throat)
    land = _rim(land,SHOULDER,.29,lambda p: abs(p.X()-cx)<8.16 and -18.91<p.Y()<-8.90)
    socket = _subtract(socket,throat)
    px,py = PORT['socket']['modelX'],-15.18
    def plug(w,h,r,start,end):
        return _slab(px-w/2,px+w/2,py-h/2,py+h/2,start,end,r)
    foam = _slab(cx-9.40,cx+9.55,-20.12,-7.26,GASKET,GASKET+1.65,3.32)
    foam = _subtract(foam,plug(9.28,3.58,1.70,GASKET-.25,GASKET+1.9))
    foam = _rim(foam,GASKET,.13,lambda p:abs(p.X()-px)<5 and abs(p.Y()-py)<2,False)
    steel = plug(9.19,3.49,1.66,GASKET+.06,GASKET+2.22)
    steel = _subtract(steel,plug(8.55,2.85,1.34,GASKET-.3,GASKET+2.4))
    steel = _rim(steel,GASKET+.06,.072,bevel=False)
    cavity = plug(9.21,3.51,1.68,GASKET+2.22,GASKET+2.67)
    tongue = plug(6.48,.57,.235,GASKET+.67,GASKET+2.22)
    tongue = _rim(tongue,GASKET+.67,.074)
    return [
        (land,"Unfluted rear panel land beside the USB counterbore"),
        (socket,"Rounded deeper throat leading to silicone socket"),
        (foam,"Ivory isolation gasket at back of USB tunnel"),
        (steel,"USB-C metal shell"),
        (cavity,"USB-C dark internal chamber"),
        (tongue,"USB-C centre tongue"),
    ]


def parts():
    # Cover the narrow assembly clearance with a continuous backing surface.
    backing = _slab(-82.49,143.37,-19.99,-4.37,SEAT,SEAT+.74,2.18,left=.10)
    result = _rear_strip()+_usb()+[(backing,"Floor of rear pocket, USB opening")]
    for solid,name in result:
        if not BRepCheck_Analyzer(solid).IsValid():
            raise RuntimeError("Invalid OCCT geometry in "+name)
    return result


def drop():
    return [
        "Concave flute with hemispherical ends",
        "Bottom tangent of the milled flute",
        "Flared counterbore around rear plate fixing",
        "Bright turning on the fastener head",
        "Shallow rim of the outer USB counterbore",
        "Set-back shoulder surrounding USB access tunnel",
        "Coved returns of wide connector recess",
    ]
