"""Common rear wall and corner datum. Z is height above the desk in mm."""
from tools_d import *
base_height=5.90
angle=radians(5.5)
def back_y(h,offset=0):
 return 60.45-pitch*(h-base_height)-offset/cos(angle)
crown_y=back_y(30.1)
# In the registered side view the outer rim is 69 native pixels from the back.
gap=69/14.3202
lip=.215
def reveal(z):
 return back_y(z,gap+lip)
# The XY section is defined in the keybed frame. Offset the whole tangent
# chain for each station, including both arcs, then transform to world space.
def profile(level,step):
 rise,run=3.49*cos(angle),4.11
 length=hypot(rise,run)
 sy=run/(length+rise)
 sx=rise/(length+run)
 pts=[(139,-49),(148.95-step,-49),
      (148.95-step,-rise-sy*step,1.42-step),
      (144.84-sx*step,-step,.92-step),(139,-step)]
 return wire(2,level,pts)
def to_world(s):
 t=gp_Trsf()
 t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(1,0,0)),angle)
 t.SetTranslationPart(gp_Vec(0,60.45,base_height))
 return BRepBuilderAPI_Transform(s,t,True).Shape()
def shoe():
 # Measured return below the seam. Carry the same slope through the
 # foundation and rear strip so a change of part never produces a V notch.
 return slab(0,-153,153,[(-65,-1),(55.18,-1),(60.45,5.37,.35),(60.45,8),(62,8),(62,42),(-65,42)])
def post_profile(shrink=0):
 w=profile(-13,shrink)
 return to_world(BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w).Face(),gp_Vec(0,0,52)).Shape())
def crest(s,d):
 from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
 from edgecut import checked
 top=(land(60.45)+1.95-base_height)*cos(angle)
 # Closed offset prism keeps the inner side, and clears above and below
 # the 45 degree cut. Rule the two tangent returns rather than faceting.
 tool=BRepOffsetAPI_ThruSections(True,True,1e-7)
 for h,t in [(-14,-.11),(top-d-.11,-.11),(top+.10,d+.10)]:
  tool.AddWire(profile(h,t))
 tool.Build()
 if not tool.IsDone():raise ValueError('post bevel')
 return checked(s,common(s,to_world(tool.Shape())),d)
