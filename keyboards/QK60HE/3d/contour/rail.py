"""Open sill on two offset planes. Coordinates are Z,Y mm in the deck frame."""
from front import prism,fillet,cut,P,BRepAlgoAPI_Common,BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2,gp_Dir
from pathlib import Path
import json
p=json.loads(Path(__file__).with_name('rail-lines.json').read_text())
za,zb=p['crossingsYminus8']
dz=lambda y:(y+8)/p['grad']
def section(s,a,b,line):
 return prism([(s*a,y,z) for z,y in line],(s*(b-a),0,0))
def edge(shape,x,amount):
 return fillet(shape,lambda a,m,b:amount if abs(abs(m[0])-x)<.0001 and abs(a[0]-b[0])<1e-5 else 0.)
def rail(s):
 # A shared dividing plane keeps the lower rail out of the end clevis.
 def land(z): return -15.56+.0958*z
 # A straight tool at each edge cuts the two negative spaces.
 # The reentrant ends have different radii in the left macro.
 sill=section(s,145.16,146.55,[
  (-18.35,land(-18.35)+.025),(-12.55,-13.16),(-11.42,-12.47),(-10.26,-12.03),(-9.32,-11.76),
  (za+dz(-11.76),-11.76),(za+dz(-3.315),-3.315),
  (zb+dz(-3.315),-3.315),(zb+dz(-11.76),-11.76),
  (36.9,-11.62),(38.87,-11.58),(38.99,land(38.99)+.025)])
 def endmill(a,m,b):
  if abs(a[0]-b[0])<1.3:return 0
  if m[1]>-4:return .88 if m[2]<18 else .61
  if -12<m[1]<-11:
   if abs(m[2])<2:return .55
   if 12<m[2]<19:return .92
  return .0
 sill=fillet(sill,endmill)
 sill=edge(sill,146.55,.055)
 # The projecting shoe below the long opening has a machined bevel before
 # it falls away to the inset frame. A second smaller drill takes the shank.
 foot=section(s,145.14,147.32,[
  (-19.22,-18.53),(-18.88,-17.68),(-18.34,land(-18.34)),(39.18,land(39.18)),
  (39.18,-11.898),(35.164,-12.269),(34.115,-17.19),
  (-17.96,-22.04),(-18.50,-21.64)])
 foot=fillet(foot,lambda a,m,b:.23 if abs(a[0]-b[0])>2 and m[2]<-15 else (.52 if abs(a[0]-b[0])>2 and abs(m[2]-35.164)<.001 else 0))
 foot=edge(foot,147.32,.032)
 for x,r,h in ((146.17,2.135,2),(144.85,1.075,1.45)):
  hole=BRepPrimAPI_MakeCylinder(gp_Ax2(P(s*x,-19.433,-15.708),gp_Dir(s,0,0)),r,h).Shape()
  foot=cut(foot,hole)
 foot=fillet(foot,lambda a,m,b:.094 if abs(abs(m[0])-147.32)<.001 and -18<m[2]<-13 and abs(((m[1]+19.433)**2+(m[2]+15.708)**2)**.5-2.135)<.001 else 0)
 return sill,foot
def drop():
 return [side+'recessed lower web and window sill' for side in ('Left ','Right ')]
def parts():
 for s,label in [(-1,'Left '),(1,'Right ')]:
  sill,foot=rail(s)
  yield sill,label+'recessed diagonal web and upper girder'
  yield foot,label+'front rail with raised diagonal shelf'
