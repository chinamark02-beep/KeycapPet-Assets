"""Front face. 01,03,09,10 are read in their native 6122/4672 px drawings.
Use 13/14 to sort surface lines from openings; Y depth in hidden areas is inferred."""
from tools_d import *
from side import roof
def fromtop(u):return (3060-u)*297.9/(5764-352)
def fromface(u):return (3065-u)*288.2/(5878-252)
def parts():
 out=[]
 def push(name,col,obj):out.append(('Apron_'+name,col,obj))
 # generate one swept top. Divide that body with planar cuts, keeping a common upper face.
 rim=-49.96
 rear=-60.45
 section=[(rear,1.15,.48),(rear,roof(rear),1.53),(-55,land(-55),2.9),(rim,land(rim),.15),(rim,1.15)]
 common_blank=slab(0,-144.1,144.1,section)
 # bed joint at z=5.65
 initial=remove(common_blank,block(-145,145,-59.3,-49.6,0,5.65))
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
  return p
 outer=fromface(292);inner=fromface(687);knee=fromface(548)
 hole=scoop([(outer,10.40,1.01),(knee,10.40,.82),(inner-2.1,4.53,1.16),(outer-.12,4.53,1.03)])
 for h in (hole,reflect(hole)):face=remove(face,h)
 # Slot length defined by centres of end arcs, not overall length.
 h=fromface(900);lo=6.02;hi=8.23
 slot=slab(1,-62,-51.8,[(-h-1.105,lo,1.105),(h+1.105,lo,1.105),(h+1.105,hi,1.105),(-h-1.105,hi,1.105)])
 face=remove(face,slot)
 face=fil(face,.215,1,rear)
 push('front','shell',fil(face,.082))
 push('lining','steel',block(-h,h,-51.84,-51.8,6.03,8.22))
 # inlaid step below the cap visible in the front and left-oblique drawings
 trim=slab(1,-60.85,-59.03,[(-126,21),(-123.4,14.55,1.25),(-121.1,12.03,2.2),(-118.9,11.67,1.45),
 (118.9,11.67,1.45),(121.1,12.03,2.2),(123.4,14.55,1.25),(126,21)])
 # split the crown from the outside rail. Return a transition ledge within the milled well.
 cut=remove(out[0][2],trim)
 sill=common(face,trim)
 well=block(-125,125,-62,-59.1,0,24)
 sill=remove(sill,well)
 push('sill','rose',fil(sill,.068))
 out[0]=('Apron_front','shell',fil(cut,.083))
 # Full bearing behind the narrow seam. Cutting through to the shelf here
 # used to leave a 5.55 mm trench across a visually level three-way meeting.
 tongue=common(initial,footprint(-.085))
 relieved=slab(0,-145,145,[(rear,roof(rear)-.108,0),(-55,land(-55)-.108,2.9),(rim,land(rim)-.108),(rim,30),(rear,30)])
 throat=remove(relieved,footprint(.055))
 tongue=remove(tongue,throat)
 centre=common(tongue,block(-neck,neck,-61,-48,0,28))
 push('span','shell',fil(centre,.148))
 endpart=common(tongue,block(end,145,-61,-48,0,28))
 both(out,'Apron_end','shell',fil(endpart,.14))
 joint=common(tongue,block(neck+.033,end-.033,-61,-48,0,28))
 both(out,'Apron_splice','rose',fil(joint,.11))
 # The underside exposes four screw wells. Two are also visible inside the angled cutouts in 03.
 for j in (1,-1):
  q=cylinder(2,j*137.30,-54.98,4.53,4.98,.89)
  notch=cylinder(2,j*137.30,-54.98,4.8,5.16,.47,6)
  push('floorstud_'+str(j),'steel',remove(fil(q,.07),notch))
 return out
