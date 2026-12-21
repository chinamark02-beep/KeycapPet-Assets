"""Transfer named analytic solids into STEP and an offline Three.js viewer.
XYZ in millimetres, same origin as the A switch plate. No unit conversion.
"""
from pathlib import Path
import sys, json, math, hashlib, importlib, base64
import numpy as np
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool, BRep_Builder
from OCP.BRepLib import BRepLib_ToolTriangulatedShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.TopAbs import TopAbs_REVERSED, TopAbs_FACE, TopAbs_SOLID
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.STEPControl import STEPControl_Writer,STEPControl_Reader,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

here=Path(__file__).resolve().parent
def scan(shape,kind):
 ex=TopExp_Explorer(shape,kind)
 while ex.More():
  yield ex.Current()
  ex.Next()

def volume(s):
 g=GProp_GProps()
 BRepGProp.VolumeProperties_s(s,g,1e-7)
 return g.Mass()

def mesh(s):
 mesher=BRepMesh_IncrementalMesh(s,.012,False,.145,True)
 assert mesher.IsDone()
 pos=[]; normals=[]; indices=[]
 for f in scan(s,TopAbs_FACE):
  face=TopoDS.Face_s(f)
  loc=TopLoc_Location()
  t=BRep_Tool.Triangulation_s(face,loc)
  if t is None: raise ValueError('unmeshed face')
  BRepLib_ToolTriangulatedShape.ComputeNormals_s(face,t)
  flipped=face.Orientation()==TopAbs_REVERSED
  tr=loc.Transformation()
  first=len(pos)-1
  for i in range(1,t.NbNodes()+1):
   pos.append(t.Node(i).Transformed(tr).Coord())
   normal=t.Normal(i).Transformed(tr)
   if flipped: normal.Reverse()
   normals.append(normal.Coord())
  for i in range(1,t.NbTriangles()+1):
   a,b,c=t.Triangle(i).Get()
   if flipped: b,c=c,b
   indices.append((a+first,b+first,c+first))
 p=np.asarray(pos,dtype='<f4')
 n=np.asarray(normals,dtype='<f4')
 ix=np.asarray(indices,dtype='<i4')
 a,b,c=p[ix].transpose(1,0,2).astype('float64')
 cross=np.cross(b-a,c-a)
 v=np.sum(a*cross)/6.
 # Remove singular triangles at collapsed poles. Keep face-local normals on sharp edges.
 ix=ix[np.linalg.norm(cross,axis=1)>1e-10]
 assert np.isfinite(p).all() and np.isfinite(n).all() and len(ix)
 def pack(x): return base64.b64encode(x.tobytes('C')).decode()
 return dict(xyz=pack(p),normal=pack(n),index=pack(ix)),dict(vertices=len(p),triangles=len(ix),meshVolume=round(v,4),bounds=[p.min(0).round(4).tolist(),p.max(0).round(4).tolist()])

def run(names):
 payload=[]; records=[]; drop=[]
 builder=BRep_Builder(); combined=TopoDS_Compound(); builder.MakeCompound(combined)
 for code in names:
  mod=importlib.import_module(code)
  if hasattr(mod,'drop'): drop.extend(mod.drop())
  for shape,name in mod.parts():
   if code=='weight':
    from OCP.gp import gp_Dir, gp_Pnt, gp_Ax1, gp_Trsf, gp_Vec
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    tr=gp_Trsf()
    tr.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(1,0,0)),math.radians(-5.5))
    tr.SetTranslationPart(gp_Vec(0,-20.4,0))
    shape=BRepBuilderAPI_Transform(shape,tr,True).Shape()
   solids=list(scan(shape,TopAbs_SOLID))
   assert solids and BRepCheck_Analyzer(shape).IsValid(), name+' invalid'
   volumes=[volume(s) for s in solids]
   assert min(volumes)>0,(name,volumes)
   builder.Add(combined,shape)
   geom,stats=mesh(shape)
   print(name, len(solids), stats['triangles'],round(sum(volumes),4),stats['meshVolume'],flush=True)
   assert abs(stats['meshVolume']-sum(volumes))<max(.005,sum(volumes)*.01), name
   payload.append(dict(name=name,source=code,**geom))
   records.append(dict(name=name,source=code,solidCount=len(solids),volume=round(sum(volumes),6),**stats))
 step=here/'QK60HE-C.step'
 writer=STEPControl_Writer()
 assert writer.Transfer(combined,STEPControl_AsIs)==IFSelect_RetDone
 assert writer.Write(str(step))==IFSelect_RetDone
 reader=STEPControl_Reader()
 assert reader.ReadFile(str(step))==IFSelect_RetDone
 reader.TransferRoots()
 back=reader.OneShape()
 pieces=list(scan(back,TopAbs_SOLID))
 assert len(pieces)==sum(row['solidCount'] for row in records)
 assert BRepCheck_Analyzer(back).IsValid(),'invalid after STEP round trip'
 v=sum(volume(x) for x in pieces)
 assert abs(v-sum(row['volume'] for row in records))<max(.001,.00001*v)
 doc=dict(units='mm',linearDeflection=.012,angularDeflection=.145,stepSha256=hashlib.sha256(step.read_bytes()).hexdigest(),solidsReadBack=len(pieces),volumeReadBack=v,parts=records)
 (here/'audit.json').write_text(json.dumps(doc,indent=2))
 (here/'solids.json').write_text(json.dumps(dict(parts=payload,drop=drop),separators=(',',':')))
 print(len(pieces),'valid solids after STEP round trip',round(v,5),'mm3')
if __name__=='__main__':
 run(sys.argv[1:] or ['front','cheeks','badge','rearpanel','weight','rail'])
