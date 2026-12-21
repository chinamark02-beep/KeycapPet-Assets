"""Front apron with blind pockets, drilled sills and continuous cutter fillets."""
from math import hypot,cos,sin,pi
from pathlib import Path
import json
from OCP.gp import gp_Pnt as P, gp_Vec, gp_Ax2, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeEdge
from OCP.GC import GC_MakeArcOfCircle
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Common
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE,TopAbs_VERTEX
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepAdaptor import BRepAdaptor_Curve

FACE=60.11
LAND=2.59
NOSE_RADIUS=LAND-.05
SPEC=json.loads(Path(__file__).with_name('front-profile.json').read_text(encoding='utf8'))
JOINT,JUNCTION,BEND,EDGE=SPEC['junctionAndBend']
BREAK=.098
SEAT=54.46
HALF_SPAN,SLOT_Y=SPEC['frontSlot']
SLOT_R=1.22
APRON='Front wall, two flared ducts and continuous slot'
CREST='Central front crest with wide top facet and drafted outer arris'

def edges(shape):
 it=TopExp_Explorer(shape,TopAbs_EDGE)
 while it.More():
  e=TopoDS.Edge_s(it.Current())
  c=BRepAdaptor_Curve(e)
  a,b=c.FirstParameter(),c.LastParameter()
  yield e,[c.Value(q).Coord() for q in (a,(a+b)*.5,b)]
  it.Next()

def fillet(shape,select):
 fn=BRepFilletAPI_MakeFillet(shape)
 for e,p in edges(shape):
  r=select(*p)
  if r: fn.Add(float(r),e)
 if not fn.NbContours(): raise ValueError('empty fillet selection')
 fn.Build()
 if not fn.IsDone(): raise ValueError('failed fillet')
 result=fn.Shape()
 assert BRepCheck_Analyzer(result).IsValid()
 return result

def prism(points,vec):
 poly=BRepBuilderAPI_MakePolygon()
 for p in points: poly.Add(P(*p))
 poly.Close()
 return extrude(poly.Wire(),vec)

def extrude(wire,vec):
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wire).Face(),gp_Vec(*vec)).Shape()

def cut(s,t):
 c=BRepAlgoAPI_Cut(s,t)
 c.SimplifyResult()
 assert c.IsDone() and BRepCheck_Analyzer(c.Shape()).IsValid()
 return c.Shape()

def cutter(points,z,r):
 p=prism([(x,y,z) for x,y in points],(0,0,FACE-z+1))
 return fillet(p,lambda a,m,b:r if abs(a[2]-b[2])>1 else 0)

def slot():
 z=54.61; x=HALF_SPAN; y=SLOT_Y; r=SLOT_R
 a,b,c,d=[P(u,v,z) for u,v in [(-x,y-r),(x,y-r),(x,y+r),(-x,y+r)]]
 w=BRepBuilderAPI_MakeWire()
 for e in (BRepBuilderAPI_MakeEdge(a,b),BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(b,P(x+r,y,z),c).Value()),
           BRepBuilderAPI_MakeEdge(c,d),BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(d,P(-x-r,y,z),a).Value())):
  w.Add(e.Edge())
 return extrude(w.Wire(),(0,0,7))

def crest():
 # Split the shallow top into a broad horizontal land, a pitched facet
 # and a much narrower break at the lip. Reuse the measured dogleg's YZ
 # section for the central span and the inboard portions of both wings.
 _,h,z=SPEC['dogleg']
 profile=[(-.24,49.89),(1.95,49.89),(2.32,50.12),(2.52,50.48),
          (2.62,53.86),(h+.34,z-.34),(h+.21,z-.16),(h,z),
          (.30,z),(.02,z-.20),(-.24,z-.70)]
 blank=prism([(-92.65,y,u) for y,u in profile],(185.30,0,0))
 return fillet(blank,lambda a,m,b: .12 if abs(m[0])>92.64 and m[1]>2.50 and 51<m[2]<53 else 0)

def duct():
 # Reconstruct the cutter profile from measured straight-edge tangencies.
 # Undo the mouth round first, then solve for the sharp inner intersection.
 x,u,top,bottom=SPEC['frontDuct']
 radius=.97
 high=top-.26; low=bottom+.26; dy=high-low
 inner=u-2.45
 for _ in range(12):
  dx=128.46-inner
  inner=u-radius*(hypot(dx,dy)+dx)/dy
 return [(x+radius,high),(128.46,high),(inner,low),(x+radius,low)]

def apron():
 # Sill and lower rollover are one wall, terminating below the existing
 # crown shoulder. The shadow under the nose follows the bottom fillet.
 half=[(121.62,-.84),(122.82,-.77),(124.67,-.04),(125.6,.01),(JOINT,.01),(JOINT,-14.95)]
 rim=half+[(-x,y) for x,y in half[::-1]]
 s=prism([(x,y,54.14) for x,y in rim],(0,0,FACE-54.14))
 s=fillet(s,lambda a,m,b:1.10 if m[1]<-14.9 and abs(m[2]-FACE)<.001 else 0)
 s=fillet(s,lambda a,m,b:BREAK if abs(abs(m[0])-JOINT)<.001 and abs(m[2]-FACE)<.001 and -12<m[1]<-1 else 0)

 s=cut(s,slot())
 s=fillet(s,lambda a,m,b:.25 if abs(m[2]-FACE)<.0001 and abs(m[0])<112 and abs(m[1]-SLOT_Y)<1.5 else 0)
 for side in (-1,1):
  points=[(side*x,y) for x,y in duct()]
  s=cut(s,cutter(points,SEAT,.97))
  s=fillet(s,lambda a,m,b:.26 if abs(m[2]-FACE)<.001 and 120<m[0]*side<142.0 and -11<m[1]<-3 else 0)
  # Deep end of the floor, visible from above but occluded in the low view.
  # The owner's front photograph shows a small ring and a glint at the
  # back of either sill. Two depths leave the annular shoulder visible.
  for radius,y in [(.85,-10.61),(.50,-11.55)]:
   bore=BRepPrimAPI_MakeCylinder(gp_Ax2(P(side*138.60,y,55.80),gp_Dir(0,1,0)),radius,1.7).Shape()
   s=cut(s,bore)
 return s

def parts():
 return [(apron(),APRON),(crest(),CREST)]

def drop():
 return ['Rolled lower apron fading into both bottom corner fillets',
 'Cast return inside trapezoidal front duct','Slope of front pocket floor with drilled bore',
 'Blind bore bottom in front duct','Counterbore inside corner pocket floor',
 'Blind wall beyond the front duct sill','Routed inner wall of the long front slot',
 'Dark blind end seen through the long front opening']
