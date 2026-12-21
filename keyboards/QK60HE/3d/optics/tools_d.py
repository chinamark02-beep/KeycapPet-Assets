"""D/E mechanical construction helpers. All inputs and OCC outputs in mm, Z up."""
from OCP.gp import gp_Pnt,gp_Vec,gp_Ax2,gp_Dir,gp_Trsf,gp_Ax1
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeEdge,
 BRepBuilderAPI_MakeFace,BRepBuilderAPI_Transform)
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common,BRepAlgoAPI_Fuse
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GC import GC_MakeArcOfCircle
from OCP.TopAbs import TopAbs_EDGE,TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from math import hypot,atan2,cos,sin,tan,radians,pi,acos,sqrt
import numpy as np
pitch=tan(radians(5.5))
def land(y):return 29.05+(y-58)*pitch
def xyz(axis,a,u,v):
 return gp_Pnt(*((a,u,v),(u,a,v),(u,v,a))[axis])
def wire(axis,a,pts):
 w=BRepBuilderAPI_MakeWire()
 arcs=[]
 for i,pt in enumerate(pts):
  p=np.array(pt[:2],dtype=float)
  b=np.array(pts[i-1][:2])-p
  c=np.array(pts[(i+1)%len(pts)][:2])-p
  h,k=map(np.linalg.norm,[b,c])
  b,c=b/h,c/k
  half=acos(max(-1.,min(1.,b@c)))/2
  r=pt[2] if len(pt)==3 else 0
  d=min(.495*min(h,k),r/tan(half)) if half>0.001 else 0
  if d<.0001:arcs.append((p,None,p))
  else:arcs.append((p+d*b,p+(b+c)*d/(2*(1+sin(half))),p+d*c))
 def q(v):return xyz(axis,a,*v)
 for i,(u,m,v) in enumerate(arcs):
  prev=arcs[i-1][-1]
  if np.linalg.norm(prev-u)>1e-7:w.Add(BRepBuilderAPI_MakeEdge(q(prev),q(u)).Edge())
  if m is not None:w.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(q(u),q(m),q(v)).Value()).Edge())
 if not w.IsDone():raise ValueError(('open',pts))
 return w.Wire()
def slab(axis,a,b,pts):
 v=[0.,0.,0.];v[axis]=b-a
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wire(axis,a,pts)).Face(),gp_Vec(*v)).Shape()
def block(x0,x1,y0,y1,z0,z1):
 return slab(2,z0,z1,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def cylinder(axis,u,v,a,b,r,n=0):
 if n:return slab(axis,a,b,[(u+r*cos(i*2*pi/n),v+r*sin(i*2*pi/n)) for i in range(n)])
 d=[0.,0.,0.];d[axis]=1
 return BRepPrimAPI_MakeCylinder(gp_Ax2(xyz(axis,min(a,b),u,v),gp_Dir(*d)),r,abs(b-a)).Shape()
def operate(a,b,op):
 x=op(a,b);x.SetFuzzyValue(1e-6);x.Build()
 if not x.IsDone():raise ValueError(str(op))
 x.SimplifyResult()
 return x.Shape()
def remove(a,b):return operate(a,b,BRepAlgoAPI_Cut)
def common(a,b):return operate(a,b,BRepAlgoAPI_Common)
def unite(a,b):return operate(a,b,BRepAlgoAPI_Fuse)
def pieces(a,kind=TopAbs_SOLID):
 e=TopExp_Explorer(a,kind)
 while e.More():
  yield e.Current()
  e.Next()
def fil(a,r,axis=None,at=None):
 f=BRepFilletAPI_MakeFillet(a)
 for obj in pieces(a,TopAbs_EDGE):
  e=TopoDS.Edge_s(obj)
  c=BRepAdaptor_Curve(e)
  if axis is not None:
   if not all(abs(c.Value(t).Coord(axis+1)-at)<1e-5 for t in (c.FirstParameter(),c.LastParameter(),(c.FirstParameter()+c.LastParameter())/2)):continue
  f.Add(r,e)
 f.Build()
 if not f.IsDone() or not BRepCheck_Analyzer(f.Shape()).IsValid():
  raise RuntimeError(('fillet failed',r,axis,at))
 from edgecut import checked
 return checked(a,f.Shape(),r)
def reflect(s):
 t=gp_Trsf();t.SetMirror(gp_Ax2(gp_Pnt(),gp_Dir(1,0,0)))
 return BRepBuilderAPI_Transform(s,t,True).Shape()
def both(target,name,mat,s):
 target.extend([(name+'_R',mat,s),(name+'_L',mat,reflect(s))])
def incline(s):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(1,0,0)),radians(5.5))
 t.SetTranslationPart(gp_Vec(0,-2.05,land(-2.05)-8.5))
 return BRepBuilderAPI_Transform(s,t,True).Shape()
