"""Parametric front shell study, OpenCascade. mm. Positive working Y points towards typist."""
from pathlib import Path
import json,base64,math,hashlib
import cv2, numpy as np
from OCP.gp import gp_Pnt,gp_Vec,gp_Ax2,gp_Dir
from OCP.GC import GC_MakeArcOfCircle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRep import BRep_Tool, BRep_Builder
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_EDGE,TopAbs_FACE,TopAbs_REVERSED
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepLib import BRepLib_ToolTriangulatedShape
from OCP.TopLoc import TopLoc_Location
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from math import pi,cos,sin
root=Path(__file__).resolve().parent
orig=root.parents[1]/'originals/official'
def items(s,kind):
 e=TopExp_Explorer(s,kind)
 while e.More():
  yield e.Current()
  e.Next()
def path(pts,z):
 wire=BRepBuilderAPI_MakeWire()
 nodes=[]
 for i,pt in enumerate(pts):
  a,b,c=[np.array(pts[j][:2],float) for j in (i-1,i,(i+1)%len(pts))]
  u,v=a-b,c-b
  l,k=np.linalg.norm(u),np.linalg.norm(v)
  u/=l;v/=k
  rad=pt[2] if len(pt)>2 else 0
  half=math.acos(np.clip(u@v,-1,1))/2
  d=min(l*.499,k*.499,rad/math.tan(half)) if rad else 0
  nodes.append((b+d*u,b+d*(u+v)/(2*(1+sin(half))),b+d*v))
 def p(a):return gp_Pnt(a[0],-a[1],z)
 for i,(a,m,b) in enumerate(nodes):
  c=nodes[i-1][-1]
  if np.linalg.norm(c-a)>.0001:wire.Add(BRepBuilderAPI_MakeEdge(p(c),p(a)).Edge())
  if np.linalg.norm(a-b)>.0001:wire.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(p(a),p(m),p(b)).Value()).Edge())
 assert wire.IsDone()
 return wire.Wire()
def slab(pts,z,h):
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(path(pts,z)).Face(),gp_Vec(0,0,h-z)).Shape()
def rect(x,y,w,h,r):return [(x,y,r),(x+w,y,r),(x+w,y+h,r),(x,y+h,r)]
def box(x,y,w,h,r,z,t):return slab(rect(x,y,w,h,r),z,t)
def disk(x,y,r,z,t):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,-y,z),gp_Dir(0,0,1)),r,t-z).Shape()
def cut(a,*bs):
 for b in bs:
  c=BRepAlgoAPI_Cut(a,b)
  assert c.IsDone()
  a=c.Shape()
 return a
def fil(s,r,z):
 f=BRepFilletAPI_MakeFillet(s)
 for e in items(s,TopAbs_EDGE):
  e=TopoDS.Edge_s(e)
  c=BRepAdaptor_Curve(e)
  if all(abs(c.Value(t).Z()-z)<1e-6 for t in (c.FirstParameter(),(c.FirstParameter()+c.LastParameter())/2,c.LastParameter())):f.Add(r,e)
 f.Build()
 assert f.IsDone(),(z,r)
 return f.Shape()
parts=[]
def add(name,mat,s,r=0,t=0):
 if r:s=fil(s,r,t)
 assert BRepCheck_Analyzer(s).IsValid() and len(list(items(s,TopAbs_SOLID)))==1,name
 parts.append((name,mat,s))
def block(name,mat,x,y,w,h,r,z,t,edge=.04):
 add(name,mat,box(x,y,w,h,r,z,t),edge,t)
def poly(cx,cy,w,h,theta,r=.03):
 v=math.radians(theta)
 return [(cx+x*cos(v)-y*sin(v),cy+x*sin(v)+y*cos(v),r) for x,y in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
def shape(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False,False)
 return np.array(b.Get())
def vol(s):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(s,p)
 return p.Mass()

def shell():
 regions=[(3.64,5.49,19.78,19.62,1.12),(47.18,5.49,76.90,19.62,1.16),(127.68,5.49,76.90,19.62,1.16),(208.35,5.49,76.90,19.62,1.16),(291.63,5.49,38.78,19.62,1.1),
          (334.22,5.49,76.99,19.62,1.32),(334.22,29.66,76.99,95.92,1.36),
          (27.14,7.76,16.47,15.10,3.0),(312.81,28.97,19.29,34.06,3.69),(312.55,65.00,19.70,38.64,1.44)]
 main=[(3.64,29.66,1.36),(311.13,29.66,1.36),(311.13,105.87,1.15),(330.25,105.87,1.15),(330.25,125.58,1.36),
 (272.39,125.58,.96),(272.39,106.99,.6),(261.46,106.99,.6),(261.46,125.58,.96),(3.64,125.58,1.36)]
 shell=box(0,0,415.05,130.81,5.1,-8.55,0)
 shell=cut(shell,*[box(*r,-10,1) for r in regions],slab(main,-10,1))
 add('frame','pink',shell,.205,0)
 block('bed','shade',1.12,1.1,412.81,128.61,4.4,-9.45,-8.55,.11)
 # Depth below the front face is schematic. The unseen lower case is outside the scope.
 return regions,main
def lcd():
 block('display.well','dark',312.91,29.07,19.09,33.86,3.64,-8.55,-.68,.10)
 block('display.rim','trim',312.97,29.14,18.97,33.72,3.56,-.68,-.11,.15)
 block('display.gasket','gasket',313.30,29.5,18.31,33.0,3.25,-.11,-.01,.04)
 block('display.lens','display',313.45,29.65,18.01,32.70,3.14,-.01,.115,.044)
 block('console.well','rose',312.67,65.11,19.46,38.4,1.28,-8.55,-1.55,.16)
 block('console.recess','gasket',313.24,66.84,11.58,5.95,2.97,-1.55,-1.13,.17)
 for i,x in enumerate((316.32,321.94)):
  add('console.ring'+str(i),'charcoal',disk(x,69.8,2.51,-1.13,-.88),.09,-.88)
  add('control.'+str(i),'silk',disk(x,69.8,2.01,-.88,1.19),.19,1.19)
 vent=disk(328.18,69.78,2.55,-1.55,-.65)
 for i in range(3):
  a=.60*(i-1)
  vent=cut(vent,slab(poly(328.18+a,69.78+a,2.34 if i!=1 else 3.45,.36,-45,.16),-1.67,-.5))
 add('console.grille','trim',vent,.047,-.65)
def matrix():
 # U-shaped stepped fascia with the lens exposed only in the right part.
 block('grid.carrier','smoke',312.81,74.37,19.15,28.98,1.08,-1.55,-1.36,.04)
 face=box(312.91,74.47,18.95,28.78,1.06,-1.36,-.18)
 face=cut(face,box(311,84.18,19.34,11.90,1.58,-2,.5),box(311,76.04,17.98,2.49,.47,-.93,1))
 for i in range(2):
  face=cut(face,slab(poly(315.85,81.65,3.36,1.21,-45+90*i,.20),-.40,.1))
 for i in range(7):face=cut(face,box(312.39,96.69+i*.78,19.90,.20,.05,-.31,.1))
 add('grid.face','rose',face,.046,-.18)
 block('grid.slot','trim',313.01,76.24,15.71,2.10,.28,-.93,-.24,.085)
 block('grid.rim','gasket',313.03,84.33,17.14,11.6,1.47,-1.36,-1.06,.08)
 block('grid.lens','smoke',313.15,84.53,16.72,11.2,1.36,-1.06,-.76,.12)
 for y in range(5):
  for x in range(5):
   block('pixel.'+str(y*5+x),'emitter',319.43+2.012*x,85.56+1.978*y,1.41,1.41,.235,-.76,-.54,.064)
 add('grid.clip','trim',slab([(312.95,86.25,.37),(317.68,86.25,.29),(319.01,94.10,.29),(312.95,94.10,.37)],-.76,.10),.093,.1)
 block('grid.inset','dark',324.67,98.05,5.75,2.30,1.15,-.18,-.097,.03)
 block('grid.pill','silk',324.84,98.17,5.41,2.06,1.02,-.097,.34,.125)
def bar():
 block('strip.mount','gasket',334.36,5.63,56.94,19.34,1.17,-8.55,-1.37,.16)
 block('strip.back','rose',334.67,5.86,48.29,18.91,.83,-1.37,-.63,.105)
 block('touch.lip','trim',334.97,16.58,47.17,7.41,1.08,-.63,-.43,.091)
 block('touch.surface','touch',335.16,16.79,46.79,6.99,.98,-.43,-.285,.058)
 for i in range(9):
  block('level.shell'+str(i),'dark',336.17+i*3.307,14.21,2.97,1.55,.77,-.63,-.45,.038)
  block('level.'+str(i),'lamp',336.25+i*3.307,14.28,2.81,1.41,.703,-.45,-.27,.052)
 strip=box(334.95,5.99,47.80,7.72,.51,-.63,.011)
 for i in range(5):strip=cut(strip,box(369.46,6.87+1.32*i,13.6,.44,.17,-.22,.4))
 add('strip.nameplate','rose',strip,.056,.011)
 cap=box(384.55,5.83,6.59,18.95,.41,-1.37,.015)
 cap=cut(cap,box(389.53,9.37,2.3,11.88,.35,-.62,1),box(387.19,8.23,.53,14.10,.25,-.37,1))
 add('strip.stop','silk',cap,.091,.015)
 block('strip.shadow','rose',387.23,8.29,.45,13.98,.2,-.37,-.26,0)
 # Symbol silhouette digitised from the same-generation official bar close-up.
 a=cv2.imread(str(orig/'08.jpg'),0)[3110:3345,1170:2600]
 cs,tree=cv2.findContours((a>75).astype('uint8'),cv2.RETR_TREE,cv2.CHAIN_APPROX_SIMPLE)
 def stroke(c,z,t):
  p=cv2.approxPolyDP(c,2.70,True)[:,0,:]
  return slab([(336.40+(x-26)*.02348,6.94+(y-24)*.0259) for x,y in p],z,t)
 for i,c in enumerate(cs):
  if tree[0,i,3]!=-1 or cv2.contourArea(c)<500:continue
  g=stroke(c,.011,.194)
  for j,inner in enumerate(cs):
   if tree[0,j,3]==i and cv2.contourArea(inner)>220:g=cut(g,stroke(inner,-.5,.8))
  add('strip.glyph'+str(i),'trim',g)
def rgb():
 block('rgb.well','dark',27.23,7.85,16.29,14.92,2.89,-8.55,-.85,.112)
 block('rgb.plate','rose',27.36,7.97,16.03,14.68,2.79,-.85,-.28,.134)
 p=slab([(27.36,7.97,2.79),(43.39,7.97,2.79),(43.39,14.45,.29),(27.36,14.45,.29)],-.28,.073)
 for y in (10.58,12.31):p=cut(p,box(29.02,y-.48,4.47,.96,.48,-.55,1))
 for j in range(5):
  for i in range(9):
   if j in (0,4) and i in (0,8):continue
   p=cut(p,disk(35.53+i*.704,9.99+j*.70,.233,-.5,1))
 add('rgb.perf','silk',p,.042,.073)
 add('rgb.button','trim',disk(39.65,18.60,1.96,-.28,1.13),.22,1.13)
