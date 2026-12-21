"""QK60 HE badge and its seat in plate coordinates (millimetres, Y up).

The Esc macro fixes the visible fall of the left slope. The top photograph
fixes both rear turns, particularly the short return beside the 3 key.
The two cuts intersect in space, so the ends don't need a diagonal seam.
"""

import json
from pathlib import Path

from OCP.BRep import BRep_Tool
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.Geom import Geom_BezierCurve
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.TopAbs import TopAbs_EDGE, TopAbs_SOLID
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt, gp_Vec


BADGE = 'Machined top badge with four flutes and recessed model mark'
SHELF = 'Radiused continuation of rear shelf into badge pocket'
SUPPORT = 'Clipped support inside the Escape badge pocket'
TOP, FOOT = 7.24, 2.34
LEFT, RIGHT = -141.03, -79.65
REAR, FRONT = -56.99, -47.72
HEEL = LEFT - 3.44
TOE = RIGHT + 3.36 * .89
RETURN = 3.27 * .89**1.91
CROWN_X = -76.50
FLUTES = json.loads(Path(__file__).with_name("rear-lines.json").read_text("utf8"))["badge"]


def _prism(points, vector, curves=None):
    """Sweep a planar closed wire. Curves map edge indices to interior poles."""
    wire = BRepBuilderAPI_MakeWire()
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        if curves and i in curves:
            poles = [p, *curves[i], q]
            array = TColgp_Array1OfPnt(1, len(poles))
            for j, point in enumerate(poles, 1):
                array.SetValue(j, gp_Pnt(*point))
            edge = BRepBuilderAPI_MakeEdge(Geom_BezierCurve(array))
        else:
            edge = BRepBuilderAPI_MakeEdge(gp_Pnt(*p), gp_Pnt(*q))
        wire.Add(edge.Edge())
    face = BRepBuilderAPI_MakeFace(wire.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(*vector)).Shape()


def _plan(points, bottom, top, curves=None):
    def lift(p):
        return p[0], bottom, p[1]
    handles = {i: list(map(lift, poles)) for i, poles in (curves or {}).items()}
    return _prism(list(map(lift, points)), (0, top - bottom, 0), handles)


def _fillet_prism(shape, axis, radius):
    """Round the generating profile before intersecting the two sweeps."""
    fillet = BRepFilletAPI_MakeFillet(shape)
    it = TopExp_Explorer(shape, TopAbs_EDGE)
    while it.More():
        edge = TopoDS.Edge_s(it.Current())
        a = BRep_Tool.Pnt_s(TopExp.FirstVertex_s(edge)).Coord()
        b = BRep_Tool.Pnt_s(TopExp.LastVertex_s(edge)).Coord()
        if abs(a[axis] - b[axis]) > 1e-5 and not fillet.Contour(edge):
            r = radius(*a) if callable(radius) else radius
            if r:
                fillet.Add(r, edge)
        it.Next()
    fillet.Build()
    if not fillet.IsDone():
        raise ValueError('The badge profile could not be rounded')
    return fillet.Shape()


def _blank():
    # The left knee rolls off a 2.79 mm fall, then continues vertically down
    # behind the wall. This leaves the clearance probes at 2.4–2.61 intact.
    section = [(HEEL, FOOT), (HEEL, TOP - 2.79), (LEFT, TOP),
               (RIGHT, TOP), (TOE, TOP - 3.92 * .89), (TOE, FOOT)]
    stock = _prism([(x, y, -59) for x, y in section], (0, 0, 14))
    stock = _fillet_prism(stock, 2, lambda x, y, z: 1.12 if FOOT < y < TOP else .045)

    # The cubic has a horizontal tangent where it meets the long rear edge.
    # Its final derivative matches the seat in rear-corners.js.
    left = LEFT - HEEL
    profile = [(HEEL, FRONT), (HEEL, REAR + 2.46), (LEFT, REAR),
               (RIGHT, REAR), (TOE, REAR + RETURN), (TOE, FRONT)]
    guide = _plan(profile, 1, 9, {
        1: [(HEEL + left / 3, REAR + 2.46 * .28 / 3), (LEFT - left / 3, REAR)],
        3: [((RIGHT + TOE) / 2, REAR)],
    })
    guide = _fillet_prism(guide, 1, lambda x, y, z: .095 if x in (HEEL, TOE) else 0)
    return BRepAlgoAPI_Common(stock, guide).Shape()


def _engrave(blank):
    stamp = json.loads((Path(__file__).parent.parent / 'model' / 'top-badge.json').read_text())
    w, h = stamp['size']

    def glyph(ring):
        path = [(-129.18 + (u / w - .5) * 18.42, -52.38 + (v / h - .5) * 3.96)
                for u, v in ring]
        return _fillet_prism(_plan(path, TOP - .38, TOP + .2), 1, .035)

    # Mill blind pockets with integral islands. Leave room for the existing
    # satin floors supplied by long-beams.js.
    counters = ((0,), (), (1,), (2, 3), (4,))
    for ring, islands in zip(stamp['outlines'], counters, strict=True):
        tool = glyph(ring)
        for index in islands:
            tool = BRepAlgoAPI_Cut(tool, glyph(stamp['counters'][index])).Shape()
        blank = BRepAlgoAPI_Cut(blank, tool).Shape()
    # The four channels are engraved with a tapered cutter. Both flanks
    # and the narrow valley belong to the same solid, including the cut
    # end at the sloping return. No intersecting tinted filler meshes.
    start = RIGHT - FLUTES['run']
    for i in range(4):
        z = REAR + FLUTES['offset'] + FLUTES['pitch'] * i
        cutter = [(.20,-.34),(-.15,-.34),(-.39,-.10),(-.39,.10),
                  (-.15,.34),(.20,.34)]
        tool = _prism([(start,TOP+dy,z+dz) for dy,dz in cutter],
                      (RIGHT-.070-start,0,0))
        tool = _fillet_prism(tool,0,lambda x,y,z: .065 if y < TOP else 0)
        blank = BRepAlgoAPI_Cut(blank, tool).Shape()
    return blank


def _shelf():
    # Continue the stepped rear crown to the 3 key. The pocket is machined
    # through the top of that continuation in a single curved pass.
    section = [(-60.11, -.70), (-60.11, 1.32), (-59.74, 2.0), (-58.48, 2.96),
               (-58.12, 3.04), (-52.11, 3.04), (-51.78, 2.97), (-50.09, 1.26),
               (-49.78, 1.10), (-47.30, 1.10), (-46.38, 1.02), (-46.06, .70),
               (-46.02, -.70)]
    stock = _prism([(-83, y, z) for z, y in section], (CROWN_X + 83, 0, 0))
    # Stay below the outside lip until its last 2 mm. A longer ramp crosses
    # the back bevel and exposes a crescent under grazing light.
    ramp = _prism([(-83, -1, -62), (-83, 2.57, -62), (-78.50, 2.57, -62),
                   (CROWN_X, 3.04, -62), (CROWN_X, -1, -62)], (0, 0, 18),
                  {2: [(-77.23, 2.57, -62), (-76.84, 2.8, -62), (-76.60, 3.04, -62)]})
    stock = BRepAlgoAPI_Common(stock, ramp).Shape()
    # End exactly on the start plane of the long crown. Leaving a narrow
    # strip here produces an upright sliver ahead of the end of the badge.
    z = REAR - .145
    contour = [(-84, z), (RIGHT, z), (CROWN_X, z + RETURN), (CROWN_X, -45), (-84, -45)]
    pocket = _plan(contour, -2, 6, {1: [((RIGHT + CROWN_X) / 2, z)]})
    pocket = _fillet_prism(pocket, 1, lambda x, y, depth: .85 if x == CROWN_X and depth < -51 else 0)
    return BRepAlgoAPI_Cut(stock, pocket).Shape()


def _support():
    # Inset the support under the metal at both ends. The previous rectangular
    # tab projected past the brushed edge when seen from behind the keyboard.
    path = [(-144.14, -48.14), (-143.18, -48.14), (-141.06, -49.83),
            (-79.18, -49.83), (-77.90, -48.14), (-77.03, -48.14),
            (-77.03, -53.64), (-80.25, -56.64), (-141.10, -56.64), (-144.14, -54.12)]
    part = _plan(path, .49, FOOT, {6: [(-77.65, -55.40), (-78.85, -56.64)],
                                   8: [(-142.6, -56.64), (-143.6, -55.51)]})
    return _fillet_prism(part, 1, lambda x, y, z: .20 if z > -51 else 0)


def parts():
    models = [(_engrave(_blank()), BADGE), (_shelf(), SHELF), (_support(), SUPPORT)]
    result = []
    for shape, name in models:
        it = TopExp_Explorer(shape, TopAbs_SOLID)
        if not it.More() or not BRepCheck_Analyzer(shape).IsValid():
            raise ValueError('Invalid solid for ' + name)
        result.append((TopoDS.Solid_s(it.Current()), name))
        it.Next()
        if it.More():
            raise ValueError('Disconnected solid for ' + name)
    return result


def drop():
    return ['Angled bottom of badge flute', 'Backing of blind cut in badge', 'Raised island inside engraved badge glyph']
