"""Parametric front shell study, OpenCascade. mm. Positive working Y points towards typist."""
from pathlib import Path
from datums import DX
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
 # The LCD and matrix move as one unit. Keep the Fn-to-arrow bridge.
 groups = ["main"]*4 + ["nav","num","num","main","screen","screen"]
 regions = [(round(x+DX[g],4),*r) for (x,*r),g in zip(regions,groups,strict=True)]
 main = [(round(x+DX["nav" if 1<=i<=6 else "main"],4),y,r)
         for i,(x,y,r) in enumerate(main)]
 shell=box(0,0,415.05,130.81,5.1,-8.55,0)
 shell=cut(shell,*[box(*r,-10,1) for r in regions],slab(main,-10,1))
 add('frame','pink',shell,.205,0)
 block('bed','shade',1.12,1.1,412.81,128.61,4.4,-9.45,-8.55,.11)
 # Top deck mates to lower.base at Z -8.55.
 return regions,main
def lettering():
 # Registered outline in pixels, original 08.jpg ROI x1170 y3110.
 # The baseline is connected metal. Preserve the counter in K and the two round segments.
 def scale(pts):
  return [(336.4+(x-26)*.02348,6.94+(y-24)*.0259,max(.055,(r[0] if r else 2.9)*.02348)) for x,y,*r in pts]
 def e(o):
  return [(o+x,y,r) for x,y,r in [(24,201,4),(2,164,45),(1,132,42),(15,100,48),(39,72,13),(84,72,14),(108,103,47),(116,136,20),(115,149,3),(16,149,4),(19,161,4),(101,161,6),(120,154,4),(112,178,8),(99,201,4)]]
 p=[(26,226),(26,201),(50,201),(26,151,85),(25,91,60),(48,42,65),(65,23,11),(97,23,12),(120,54,67),(136,91,56),(135,158),(153,158),(153,201),
 (170,201),(165,74),(178,74),(182,148),(195,148),(198,74),(242,74),(244,148),(257,148),(260,74),(275,74),(270,201),
 *e(291),
 (423,201),(423,155),(454,155),(454,131),(423,131),(423,74),(455,74),(455,106),(464,106),(483,73,7),(516,73,9),(535,103,44),(546,144),(534,144),(531,131),(469,131),(469,155),(515,155),(515,201),
 (606,201),(588,168,60),(588,134),(558,134),(558,75),(584,75),(588,46),(601,46),(601,75),(671,75),(671,134),(601,134),(601,155),(669,155),(672,148),(686,148),(676,180,28),(665,201),
 (731,201),(686,74),(700,74),(713,104),(772,104),(785,74),(798,74),(756,201),
 (817,201),(817,24),(831,24),(831,62),(897,62),(916,24),(928,24),(903,85,24),(903,145,28),(927,201),
 *e(931),
 (1090,201),(1046,74),(1060,74),(1074,104),(1130,104),(1143,74),(1156,74),(1114,201),
 (1182,201),(1170,181,31),(1161,153),(1174,153),(1181,162),(1261,162),(1263,150),(1177,150,12),(1163,140,19),(1162,113,24),(1176,87,26),(1195,72,8),(1245,72,13),(1267,95,41),(1279,136),(1264,136),(1258,127),(1182,127),(1180,138),(1264,138,13),(1280,150,22),(1280,181,18),(1269,201),
 (1425,201),(1425,226)]
 metal=slab(scale(p),.011,.238)
 for hole in [[(212,201),(214,133),(225,133),(227,201)],[(831,201),(831,169),(896,169),(911,201)]]:
  metal=cut(metal,slab(scale(hole),-.2,.5))
 add('strip.glyph','polished',metal,.019,.238)
 cx,cy=336.4+(1360-26)*.02348,6.94+(81-24)*.0259
 dot=cut(disk(cx,cy,1.562,.011,.238),slab(poly(cx,cy,4,.345,-45),-.5,.5))
 for i,sp in enumerate(items(dot,TopAbs_SOLID)):add('strip.symbol'+str(i),'polished',TopoDS.Solid_s(sp),.035,.238)
