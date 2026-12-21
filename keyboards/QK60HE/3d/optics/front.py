"""Front face. 01,03,09,10 are read in their native 6122/4672 px drawings.
Use 13/14 to sort surface lines from openings; Y depth in hidden areas is inferred."""
from tools_d import *
from side import roof
from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer

def _flat(a,width,*picks):
 # Seed only the requested contours. OCC follows tangencies around their arcs.
 operation=BRepFilletAPI_MakeChamfer(a)
 for pick in picks:
  for raw in pieces(a,TopAbs_EDGE):
   edge=TopoDS.Edge_s(raw)
   c=BRepAdaptor_Curve(edge)
   xyz=[c.Value(t).Coord() for t in (c.FirstParameter(),(c.FirstParameter()+c.LastParameter())/2,c.LastParameter())]
   if all(pick(*p) for p in xyz):
    operation.Add(width,edge)
    break
  else:raise RuntimeError(('missing apron arris',width))
 operation.Build()
 if not operation.IsDone() or not BRepCheck_Analyzer(operation.Shape()).IsValid():
  raise RuntimeError(('apron chamfer failed',width))
 return operation.Shape()

def fromtop(u):return (3060-u)*297.9/(5764-352)
def fromface(u):return (3065-u)*288.2/(5878-252)
def parts():
 out=[]
 def push(name,col,obj):out.append(('Apron_'+name,col,obj))
 # generate one swept top. Divide that body with planar cuts, keeping a common upper face.
 rim=-49.96
 rear=-60.45
 section=[(rear+.40,1.15,.045),(rear,1.55,.045),(rear,roof(rear),1.53),(-55,land(-55),.24),(rim-.195,land(rim-.195),.04),(rim,land(rim)-.195,.04),(rim,1.15)]
 common_blank=slab(0,-144.1,144.1,section)
 # bed joint at z=5.65
 initial=remove(common_blank,block(-145,145,-59.3,-49.6,0,5.65))
 # Inferred rebate for the white return visible through the triangular ear.
 relief=block(142.69,145,-52.66,-49.64,5.665,12.66)
 initial=remove(remove(initial,relief),reflect(relief))
 # The 14-RF vertical split continues over the tangent crown, along both caps.
 # Ease only the last 0.065 mm of the bearing next to the side shell.
 rim_tool=wire(0,144.1,[(rear+.065,11),(rear+.065,roof(rear)-.065,1.53),
  (-55+.065,land(-55)-.065,.24),(rim+.5,land(rim+.5-.065)-.065),
  (rim+.5,24),(-61,24),(-61,11)])
 v_bevel=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(rim_tool).Face(),gp_Vec(-.13,-.13,.13)).Shape()
 initial=remove(remove(initial,v_bevel),reflect(v_bevel))
 # lands of 09-LF and 10-RF fall on identical runs. 01 anchors the discontinuity near Alt.
 end=fromtop(1300);neck=fromtop(1358)
 contour=[(0,-58.68),(fromtop(964),-58.68,.62),(fromtop(920),-57.34,.64),
  (fromtop(502),-57.34,.66),(144.1,-54.48,.095)]
 path=[(-a,b,r) for a,b,*rest in contour[:0:-1] for r in [rest[0]]]+contour
 def footprint(k):
  return slab(2,12.66,26,[(a,b+k,*r) for a,b,*r in path]+[(144.1,-48),(-144.1,-48)])
 # long face and two angled holes. The floors meet the underlying front band.
 face=remove(initial,footprint(-.085))
 def scoop(points):
  p=slab(1,-62,-50.12,points)
  return fil(p,.54,1,-50.12)
 outer=fromface(292);inner=fromface(687);knee=fromface(548)
 hole=scoop([(outer,10.40,1.01),(knee,10.40,.82),(inner-2.1,4.53,1.16),(outer-.12,4.53,1.03)])
 for h in (hole,reflect(hole)):face=remove(face,h)
 # Slot length defined by centres of end arcs, not overall length.
 h=fromface(900)
 def capsule(a,b,rad):
  return slab(1,a,b,[(-h-rad,7.125-rad,rad),(h+rad,7.125-rad,rad),
   (h+rad,7.125+rad,rad),(-h-rad,7.125+rad,rad)])
 face=remove(face,capsule(-62,-55.9,.875))
 face=remove(face,capsule(-56,-51.8,.708))
 def lip(at,side=0):
  return lambda x,y,z: abs(y-rear)<1e-5 and abs(z-at)<1e-5 and side*x>=0
 face=_flat(face,.38,lip(10.4,1),lip(10.4,-1))
 face=_flat(face,.31,lip(8.0))
 push('front','shell',face)
 push('lining','steel',capsule(-51.84,-51.8,.685))
 # inlaid step below the cap visible in the front and left-oblique drawings
 trim=slab(1,-60.85,-59.03,[(-126,21),(-123.4,14.55,1.25),(-121.1,12.03,2.2),(-118.9,11.67,1.45),
 (118.9,11.67,1.45),(121.1,12.03,2.2),(123.4,14.55,1.25),(126,21)])
 # split the crown from the outside rail. Return a transition ledge within the milled well.
 cut=remove(out[0][2],trim)
 sill=common(face,trim)
 sill=common(sill,block(-128,128,-59.95,-58,0,24))
 well=slab(1,-62,-59.10,[(-127,22),(-122.25,14.92,1.4),(-120.35,13.03,1.55),(-118.72,12.70,1.2),
 (118.72,12.70,1.2),(120.35,13.03,1.55),(122.25,14.92,1.4),(127,22)])
 sill=remove(sill,well)
 push('sill','rose',fil(sill,.028))
 cut=_flat(cut,.18,lip(11.67))
 # At each end a narrow planar break terminates before the side bearing.
 c=slab(2,0,25,[(143.41,-61),(145,-59.41),(145,-61)])
 cut=remove(remove(cut,c),reflect(c))
 # Roll the lower chamfer into the adjacent clevis radius at both ends.
 from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
 blend=BRepOffsetAPI_ThruSections(True,True)
 for x0,r in [(141.75,.49),(144.1,1.66)]:
  blend.AddWire(wire(0,x0,[(-60.45,1.15,r),(-60.45,5),(-62,5),(-62,0),(-56,0),(-56,1.15)]))
 blend.Build()
 rounded=blend.Shape()
 cut=remove(remove(cut,rounded),reflect(rounded))
 out[0]=('Apron_front','shell',cut)
 # Full bearing behind the narrow seam. Cutting through to the shelf here
 # used to leave a 5.55 mm trench across a visually level three-way meeting.
 tongue=common(initial,footprint(-.085))
 relieved=slab(0,-145,145,[(rear,roof(rear)-.108,0),(-55,land(-55)-.108,.24),(rim,land(rim)-.108),(rim,30),(rear,30)])
 throat=remove(relieved,footprint(.055))
 tongue=remove(tongue,throat)
 # Sweep the actual joint path uphill, trimming its leading arris in a plane.
 # An inclined profile follows the crown. The curved footprint bends continue
 # through the chamfer, including where the rim crosses the crown break.
 from OCP.gp import gp_GTrsf,gp_Mat,gp_XYZ
 from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
 margin=.094
 profile=wire(2,0,[(a,b+.055,*r) for a,b,*r in path]+[(144.1,-66),(-144.1,-66)])
 tool=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(profile).Face(),gp_Vec(0,5,5*.30)).Shape()
 tr=gp_GTrsf(gp_Mat(1,0,0,0,1,0,0,pitch+.407,1),gp_XYZ(0,0,roof(-55)+55*(pitch+.407)-margin))
 tongue=remove(tongue,BRepBuilderAPI_GTransform(tool,tr,True).Shape())
 def eased(shape,x0,direction):
  # Follow each of the two slopes separately at the transverse splice.
  for gradient in [pitch,pitch+.407]:
   b=land(-55)+55*gradient-.115
   profile=wire(0,x0,[(-62,b-62*gradient),(-48,b-48*gradient),(-48,28),(-62,28)])
   cutter=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(profile).Face(),gp_Vec(direction*2,0,2)).Shape()
   shape=remove(shape,cutter)
  return shape
 centre=common(tongue,block(-neck,neck,-61,-48,0,28))
 push('span','shell',eased(eased(centre,neck,-1),-neck,1))
 endpart=common(tongue,block(end,145,-61,-48,0,28))
 both(out,'Apron_end','shell',eased(endpart,end,1))
 joint=common(tongue,block(neck+.033,end-.033,-61,-48,0,28))
 both(out,'Apron_splice','rose',eased(eased(joint,neck+.033,1),end-.033,-1))
 # The underside exposes four screw wells. Two are also visible inside the angled cutouts in 03.
 for j in (1,-1):
  q=cylinder(2,j*137.30,-54.98,4.53,4.98,.89)
  notch=cylinder(2,j*137.30,-54.98,4.8,5.16,.47,6)
  push('floorstud_'+str(j),'steel',remove(fil(q,.07),notch))
 return out
