"""Millimetres. Shared OpenCascade sketch primitives from the studio tools."""
from pathlib import Path
import json,base64,math,hashlib
import numpy as np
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



def binary(a,dtype):
 return base64.b64encode(np.asarray(a,dtype).tobytes()).decode('ascii')
def mesh(s):
 BRepMesh_IncrementalMesh(s,.018,False,.23,True)
 vv=[];nn=[];ff=[]
 for face in items(s,TopAbs_FACE):
  f=TopoDS.Face_s(face)
  loc=TopLoc_Location()
  t=BRep_Tool.Triangulation_s(f,loc)
  assert t is not None
  BRepLib_ToolTriangulatedShape.ComputeNormals_s(f,t)
  tf=loc.Transformation(); flip=f.Orientation()==TopAbs_REVERSED
  base=len(vv)-1
  for k in range(1,t.NbNodes()+1):
   vv.append(t.Node(k).Transformed(tf).Coord())
   n=t.Normal(k).Transformed(tf)
   if flip:n.Reverse()
   nn.append(n.Coord())
  for k in range(1,t.NbTriangles()+1):
   a,b,c=t.Triangle(k).Get()
   if flip:b,c=c,b
   ff.append([base+a,base+b,base+c])
 a,b,c=np.array(vv)[ff].transpose(1,0,2)
 cross=np.cross(b-a,c-a)
 assert np.all((cross*np.array(nn)[ff].mean(1)).sum(1)>-1e-7)
 return dict(p=binary(vv,'<f4'),n=binary(nn,'<f4'),i=binary(ff,'<u4'))
