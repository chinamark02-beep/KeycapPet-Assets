"""A flared, radiused blank intersected with a side elevation, then drilled.
The cutter axis stays straight through the mitre. Keep the screws circular.
"""
from OCP.gp import gp_Trsf,gp_Ax2,gp_Dir,gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from front import prism,fillet,cut,P,BRepAlgoAPI_Common,BRepPrimAPI_MakeCylinder,FACE,LAND,NOSE_RADIUS,JOINT,BREAK,JUNCTION,BEND,EDGE

def blank():
 # The outer contour and side elevation share the tangent of the front lip.
 section=[(34.17,-17.26),(35.25,-12.31),(39.53,-11.91),(40.33,-11.31),
          (46.78,-3.29),(46.11,-2.04),(45.49,-1.89),(39.10,-1.89),
          (39.10,LAND),
          # Tangent of the same lower R1.10 arc as the apron, carried
          # along the inclined base without an extra flat on the underside.
          (FACE,LAND),(FACE,-14.85265)]
 side=prism([(JOINT,y,z) for z,y in section],(5.,0,0))
 def corner(a,m,b):
  if abs(a[0]-b[0])<4.9: return 0
  if m[2]>60: return NOSE_RADIUS if m[1]>0 else 1.10
  if abs(m[2]-39.1)<.01:return 0
  if abs(m[2]-46.78)<.01:return 0
  return .41
 side=fillet(side,corner)
 plan=[(JOINT-.4,30),(147.34,30),(147.34,46.26),(148.95,50.79),
       (148.95,55.83),(145.15,60.65),(JOINT-.4,60.65)]
 top=prism([(x,-20,z) for x,z in plan],(0,25,0))
 top=fillet(top,lambda a,m,b: (2.25 if m[2]>55 else 1.1) if abs(b[1]-a[1])>20 and m[0]>147 and m[2]>44 else 0)
 s=BRepAlgoAPI_Common(side,top).Shape()
 # Small exterior edge break. Do not extend it across the mating land.
 s=fillet(s,lambda a,m,b:.205 if abs(m[0]-148.95)<.001 and m[1]>2.46 else 0)
 # Round the three corners of the clear aperture with tangent arcs.
 window=prism([(143,y,z) for z,y in [(44.45,-12.05),(53.22,-1.66),(53.33,-11.54)]],(8,0,0))
 window=fillet(window,lambda a,m,b: .96 if abs(b[0]-a[0])>7 else 0)
 s=cut(s,window)
 s=fillet(s,lambda a,m,b:.215 if m[0]>148.94 and 53.22<m[2]<53.33 and -9<m[1]<-4 else 0)
 # Each angled counterbore has a flat floor and a smaller concentric pilot.
 for y in (-3.94,-11.85):
  normal=gp_Dir(.958244,0,.285951)
  for x,r,length in [(146.38,1.94,4.0),(143.65,1.06,3.15)]:
   tool=BRepPrimAPI_MakeCylinder(gp_Ax2(P(x,y,56.40+(x-146.38)*.285951/.958244),normal),r,length).Shape()
   s=cut(s,tool)
  s=fillet(s,lambda a,m,b:.145 if m[0]>148.94 and 54<m[2]<55.4 and abs(m[1]-y)<2 else 0)
 # Fine edge break at the interface with the front panel. Its seam is
 # visible from a grazing angle while both sides stay on a common datum.
 return fillet(s,lambda a,m,b:BREAK if abs(m[0]-JOINT)<.0001 and abs(m[1]-LAND)<.001 and m[2]>40 else 0)

def split_flange(s):
 # Run the short return seam up from the large window. Both solids inherit
 # the same plane and outside radius. Only the exposed cut lips are broken.
 def dividing_z(y):return 51.72+.918*(y-LAND)
 tool=prism([(140,y,z) for z,y in [(30,-5),(dividing_z(-5),-5),(dividing_z(6),6),(30,6)]],(14,0,0))
 extension=BRepAlgoAPI_Common(s,tool).Shape()
 nose=cut(s,tool)
 def relief(a,m,b):
  return .022 if abs(m[2]-dividing_z(m[1]))<.0001 and m[0]>147 and abs(a[1]-b[1])>1 else 0
 nose=fillet(nose,relief)
 extension=fillet(extension,relief)
 # On the side face the oblique break is wider than on the top. Cut both
 # lips with a common V tool following the two tangents of the outer flare.
 for slope in [1.61/(50.79-46.26),0.]:
  z=46.15
  x=148.95+slope*(z-50.79)
  y=LAND+(z-51.72)/.918
  tool=prism([(x-.235,y,z),(x+.6,y-1.53,z),(x+.6,y+1.53,z)],(slope*7,7/.918,7))
  nose=cut(nose,tool)
  extension=cut(extension,tool)
 return nose,extension

def split_land():
 # One parent surface on both sides of the diagonal. The only relief on
 # either side of the parting line is the small edge break on each solid.
 start=125.65
 face=prism([(start,y,z) for z,y in ((49.89,.01),(49.89,LAND),(FACE,LAND),(FACE,.01))],(JOINT-start,0,0))
 face=fillet(face,lambda a,m,b:NOSE_RADIUS if m[2]>60 and abs(a[0]-b[0])>17 and m[1]>2.58 else 0)
 # Extend the registered line beyond the parent blank to cut both parts
 # from the same tool. The three-way junction stays coplanar.
 slope=(EDGE-JUNCTION)/(JOINT-BEND)
 boundary=[(123.,47.),(146.,47.),(146.,JUNCTION-(146.-JOINT)*slope),(BEND,EDGE),(123.,EDGE)]
 divider=prism([(x,-1,z) for x,z in boundary],(0,6.,0))
 divider=fillet(divider,lambda a,m,b:.91 if abs(m[0]-BEND)<.0001 and abs(a[1]-b[1])>5 else 0)
 wing=BRepAlgoAPI_Common(face,divider).Shape()
 shoulder=cut(face,divider)
 def soften(a,m,b):
  if abs(m[1]-LAND)>.001 or abs(m[0]-start)<.001: return 0
  if abs(m[0]-JOINT)<.001 or m[2]<50 or (53.3<m[2]<EDGE+.01): return BREAK
  return 0
 return fillet(wing,soften),fillet(shoulder,soften)

def parts():
 s,ext=split_flange(blank())
 flip=gp_Trsf();flip.SetMirror(gp_Ax2(gp_Pnt(),gp_Dir(1,0,0)))
 def mirror(part):return BRepBuilderAPI_Transform(part,flip,True).Shape()
 wing,shoulder=split_land()
 def liner(side):
  return prism([(side*143.95,y,z) for z,y in [(41.8,-12.6),(51.72,-1.2),(54.,-1.2),(54.,-12.95)]],(-side*1.3,0,0))
 pieces=[(liner(sign),name+' inset behind triangular port') for sign,name in [(1,'Right'),(-1,'Left')]]
 for piece,title in [(s,'front clevis with triangular opening'),(ext,'sculpted upper flange extension'),(wing,'crown end wing'),(shoulder,'rolled apron shoulder')]:
  pieces.extend([(piece,'Right '+title),(mirror(piece),'Left '+title)])
 return pieces

def drop():
 return [side+' '+suffix for side in ('Left','Right') for suffix in (
  'triangular opening with splayed entrance and deep inner return',
  'triangular port extension','end of sloping partition between pad and front sight')]
