"""Mk2 pink, external panel inserts and optics. All offsets in mm relative to top deck.
Reconstruction from 12 (colour), 08/09 (front), 25 and 30 (detail)."""
from solid import *
from OCP.gp import gp_Circ
from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer

def bevel(s,z,width):
 f=BRepFilletAPI_MakeChamfer(s)
 for e in items(s,TopAbs_EDGE):
  e=TopoDS.Edge_s(e)
  c=BRepAdaptor_Curve(e)
  if all(abs(c.Value(t).Z()-z)<1e-6 for t in (c.FirstParameter(),(c.FirstParameter()+c.LastParameter())/2,c.LastParameter())):f.Add(width,e)
 f.Build()
 assert f.IsDone(),(z,width)
 return f.Shape()
def surround(n,mat,ext,inner,z,t,w,soft=False):
 s=cut(box(*ext,z,t),box(*inner,z-.1,t+.1))
 add(n,mat,(fil(s,w,t) if soft else bevel(s,t,w)))
def through(out,holes,z,t):
 # Add internal contours to a single planar face, then extrude the perforated plate.
 face=BRepBuilderAPI_MakeFace(path(out,z),True)
 for x,y,r in holes:
  circ=gp_Circ(gp_Ax2(gp_Pnt(x,-y,z),gp_Dir(0,0,1)),r)
  wire=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circ).Edge()).Wire()
  face.Add(wire)
 return BRepPrimAPI_MakePrism(face.Face(),gp_Vec(0,0,t-z)).Shape()
def lcd():
 block('display.well','dark',312.91,29.07,19.09,33.86,3.64,-8.55,-.86,.10)
 surround('display.rim','rimmed',(312.96,29.12,18.99,33.76,3.56),(313.35,29.55,18.21,32.9,3.23),-.86,-.028,.138)
 block('display.gasket','gasket',313.36,29.56,18.19,32.88,3.22,-.86,-.598,.067)
 block('display.active','display',313.49,29.69,17.93,32.62,3.11,-.598,-.46,.037)
 block('display.lens','glass',313.45,29.65,18.01,32.70,3.14,-.46,-.115,.147)
 # A shallow satin tray cups two concentric buttons. A dark plinth is exposed through the three vent slots.
 well=fil(box(312.88,65.32,19.04,9.16,1.20,-1.55,.54),.31,-1.55)
 tray=cut(box(312.67,65.11,19.46,38.4,1.28,-8.55,-.13),well,box(312.45,74.23,19.95,30,.14,-1.55,.4))
 add('console.well','satin',tray,.068,-.13)
 block('console.recess','gasket',313.24,66.84,11.58,5.95,2.97,-1.55,-1.05,.26)
 for i,x in enumerate((316.32,321.94)):
  bore=disk(x,69.8,2.055,-1.18,-.25)
  add('console.ring'+str(i),'trim',cut(disk(x,69.8,2.52,-1.05,-.68),bore),.09,-.68)
  add('console.seat'+str(i),'dark',cut(disk(x,69.8,2.23,-.68,-.57),bore),.051,-.57)
  add('control.'+str(i),'silk',bevel(disk(x,69.8,2.02,-.57,1.19),1.19,.155))
 add('console.mesh','black',disk(328.18,69.78,2.16,-1.55,-1.39))
 vent=disk(328.18,69.78,2.28,-1.39,-.59)
 for i in range(3):
  a=.68*(i-1)
  vent=cut(vent,slab(poly(328.18+a,69.78+a,2.28 if i!=1 else 2.84,.39,-45,.19),-1.67,-.5))
 add('console.grille','satin',vent,.085,-.59)
def matrix():
 block('grid.carrier','black',312.81,74.37,19.15,28.98,1.08,-1.55,-1.36,.04)
 # Separate bridge, reflector strip, and fascia. Seam across top of the X.
 top=slab([(312.91,74.47,.18),(331.86,74.47,.28),(331.86,78.44,.21),(329.04,78.44,.22),(329.04,76.04,.70),(312.91,76.04,.12)],-1.36,-.095)
 add('grid.bridge','rose',bevel(top,-.095,.085))
 block('grid.slot','mirror',313.01,76.24,15.71,2.10,.28,-1.36,-.351,.109)
 face=slab([(312.91,78.55,.31),(331.86,78.55,.31),(331.86,103.25,1.06),(312.91,103.25,1.06)],-1.36,-.18)
 face=cut(face,box(311,84.18,19.34,11.90,1.58,-2,.5))
 face=bevel(face,-.18,.117)
 for i in range(2):
  face=cut(face,slab(poly(315.76,81.45,3.71,1.57,-45+90*i,.25),-.49,.1))
 for i in range(6):face=cut(face,box(312.39,96.60+i*.76,19.90,.19,.05,-.34,.1))
 face=cut(face,box(324.61,97.99,5.87,2.42,1.21,-.68,.1))
 add('grid.face','rose',face,.024,-.18)
 block('grid.rim','gasket',313.03,84.33,17.14,11.6,1.47,-1.36,-1.17,.08)
 block('grid.lens','smoke',313.15,84.53,16.72,11.2,1.36,-1.17,-1.01,.077)
 for y in range(5):
  for x in range(5):
   block('pixel.'+str(y*5+x),'emitter',319.38+2.012*x,85.51+1.978*y,1.51,1.51,.28,-1.01,-.81,.098)
 block('grid.cover','tinted',317.78,84.66,12.06,10.97,1.25,-.81,-.41,.167)
 # A folded foot on the left, then a higher trapezoid above the dark reveal.
 add('grid.foot','smoke',slab([(313.17,86.25,.16),(317.51,86.25,.19),(317.51,94.10,.17),(313.17,94.10,.17)],-1.01,-.38),.066,-.38)
 add('grid.clip','rose',bevel(slab([(312.95,86.25,.26),(317.68,86.25,.28),(319.01,94.10,.23),(312.95,94.10,.18)],-.38,.158),.158,.123))
 block('grid.fold','polished',313.18,86.43,1.22,7.49,.12,.158,.36,.089)
 add('grid.inset','dark',cut(box(324.67,98.05,5.75,2.30,1.15,-.68,-.185),box(324.79,98.14,5.50,2.12,1.06,-.57,.11)),.034,-.185)
 block('grid.pill','silk',324.84,98.17,5.41,2.06,1.02,-.185,.46,.139)
def bar():
 block('strip.mount','gasket',334.36,5.63,56.94,19.34,1.17,-8.55,-1.57,.16)
 block('strip.back','rose',334.67,5.86,48.29,18.91,.83,-1.57,-.98,.105)
 # Raised rim surrounds a real perforated touch membrane with a dark backing.
 surround('touch.lip','rose',(334.81,16.06,48.02,8.47,.71),(335.10,16.73,46.91,7.11,1.02),-.98,-.095,.116)
 block('touch.mesh','black',335.16,16.79,46.79,6.99,.98,-.98,-.774,.037)
 holes=[(358.555+(i-27)*.833,20.285+(j-3)*.868,.282) for j in range(7) for i in range(55) if not (j in (0,6) and i in (0,54))]
 pad=through(rect(335.16,16.79,46.79,6.99,.98),holes,-.774,-.312)
 add('touch.surface','touch',pad)
 for i in range(9):
  block('level.shell'+str(i),'dark',336.17+i*3.307,14.21,2.97,1.55,.77,-.98,-.61,.038)
  block('level.'+str(i),'lamp',336.25+i*3.307,14.28,2.81,1.41,.703,-.61,-.37,.052)
 strip=bevel(box(334.95,5.99,47.80,7.72,.51,-.98,.011),.011,.395)
 for i in range(5):strip=cut(strip,box(369.46,6.87+1.32*i,13.6,.44,.17,-.22,.4))
 add('strip.nameplate','rose',strip,.042,.011)
 cap=box(384.55,5.83,6.59,18.95,.41,-1.57,.015)
 cap=cut(cap,box(389.53,9.37,2.3,11.88,.35,-.62,1),box(387.19,8.23,.53,14.10,.25,-.37,1))
 add('strip.stop','silk',cap,.091,.015)
 block('strip.shadow','rose',387.23,8.29,.45,13.98,.2,-.37,-.26,0)
 lettering()
def rgb():
 block('rgb.well','trim',27.23,7.85,16.29,14.92,2.89,-8.55,-1.12,.112)
 bore=disk(39.65,18.6,1.99,-.97,.51)
 add('rgb.plate','rose',cut(box(27.42,8.04,15.91,14.55,2.72,-1.12,-.62),bore),.12,-.62)
 block('rgb.baffle','black',27.61,8.26,15.56,5.95,1.95,-.62,-.53,.037)
 p=slab([(27.42,8.04,2.72),(43.33,8.04,2.72),(43.33,14.65,.39),(27.42,14.65,.39)],-.53,.218)
 p=bevel(p,.218,.191)
 for y in (10.58,12.31):p=cut(p,box(29.02,y-.48,4.47,.96,.48,-.65,1))
 for j in range(5):
  for i in range(9):
   if j in (0,4) and i in (0,8):continue
   p=cut(p,disk(35.53+i*.704,9.99+j*.70,.233,-.66,1))
 add('rgb.perf','silk',p,.046,.218)
 add('rgb.seat','trim',cut(disk(39.65,18.60,2.12,-.62,-.45),bore),.04,-.45)
 add('rgb.button','polished',disk(39.65,18.60,1.96,-.45,.94),.205,.94)

# Translate each assembled module rigidly, including the cutouts and emitters.
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
def assemble(build, group):
 start=len(parts)
 build()
 if not DX[group]: return
 tr=gp_Trsf()
 tr.SetTranslation(gp_Vec(DX[group],0.,0.))
 for i in range(start,len(parts)):
  name,mat,part=parts[i]
  parts[i]=name,mat,BRepBuilderAPI_Transform(part,tr,True).Shape()
