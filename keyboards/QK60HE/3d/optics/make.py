"""Revision E of linework assembly D. Python/OCP. No import or opening of any other model."""
import json,sys,hashlib,base64,time
from pathlib import Path
from tools_d import *
from facet import smallfaces
import side,front,floor,deck,rear
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRep import BRep_Tool,BRep_Builder
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS_Compound
from OCP.BRepLib import BRepLib_ToolTriangulatedShape
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
out=Path(__file__).resolve().parent
def extent(s):
 b=Bnd_Box()
 BRepBndLib.AddOptimal_s(s,b,False,False)
 return np.array(b.Get()).round(6)
def vol(s):
 p=GProp_GProps()
 BRepGProp.VolumeProperties_s(s,p)
 return p.Mass()
def pack(a):
 return base64.b64encode(a.tobytes()).decode()
def triangulate(name,s):
 BRepMesh_IncrementalMesh(s,.016,False,.17,True)
 positions=[];normals=[];index=[];ranges=[];faces=[]
 marks=smallfaces(s) if name.startswith(("Apron_","Side_","rear_","floor_")) else set()
 for face in pieces(s,TopAbs_FACE):
  f=TopoDS.Face_s(face)
  loc=TopLoc_Location()
  tri=BRep_Tool.Triangulation_s(f,loc)
  if not tri:raise RuntimeError('No mesh: '+name)
  BRepLib_ToolTriangulatedShape.ComputeNormals_s(f,tri)
  t=loc.Transformation()
  rev=f.Orientation()==TopAbs_REVERSED
  ofs=len(positions)-1
  faces.append(tri.NbNodes())
  if hash(face) in marks:ranges.append([ofs+1,tri.NbNodes()])
  for k in range(1,tri.NbNodes()+1):
   p=tri.Node(k).Transformed(t)
   n=tri.Normal(k).Transformed(t)
   if rev:n.Reverse()
   positions.append((p.X(),p.Z(),-p.Y()))
   normals.append((n.X(),n.Z(),-n.Y()))
  for k in range(1,tri.NbTriangles()+1):
   a,b,c=tri.Triangle(k).Get()
   if rev:b,c=c,b
   index.append((ofs+a,ofs+b,ofs+c))
 p=np.array(positions,'<f4');n=np.array(normals,'<f4');i=np.array(index,'<u4')
 a,b,c=p[i].transpose(1,0,2)
 cross=np.cross(b-a,c-a)
 nz=np.linalg.norm(cross,axis=1)>1e-8
 if not (np.isfinite(p).all() and np.isfinite(n).all()):raise ValueError(name)
 valid=(np.linalg.norm(n,axis=1)>.99).all()
 wrong=int(((n[i].mean(1)*cross).sum(1)<-1e-8).sum())
 if not valid or wrong:print('normals',name,valid,wrong)
 return dict(p=pack(p),n=pack(n),i=pack(i[nz]),facets=ranges,faces=faces),int(nz.sum()),wrong
def assembly():
 # The two window floors cross the common datum shared with the tray.
 fl=floor.build()
 for i,(name,mat,s) in enumerate(fl):
  if name=='floor_foundation':
   well=slab(2,4.53,6.35,[(119.54,-60),(141.9,-60),(141.9,-50.23,.97),(119.54,-50.23,.97)])
   fl[i]=(name,mat,remove(remove(s,well),reflect(well)))
 parts=side.parts()+front.parts()+fl+rear.build()+deck.parts()
 from shoulder import shoe
 heel_cut=shoe()
 for i,(name,mat,part) in enumerate(parts):
  if name in ('Tray_rear','Side_heel_R','Side_heel_L','floor_rear_edge','floor_foundation'):
   parts[i]=(name,mat,common(part,heel_cut))
 return parts
def run():
 start=time.perf_counter()
 parts=assembly()
 solids=[];boxes=[];count=0;tests=0;clashes=[];data=[];wrong=0;info=[]
 print('built',len(parts),round(time.perf_counter()-start,2),flush=True)
 for k,(name,mat,body) in enumerate(parts):
  valid=BRepCheck_Analyzer(body).IsValid()
  S=list(pieces(body))
  if not valid or len(S)!=1 or vol(body)<.00001:raise ValueError((name,valid,len(S),vol(body)))
  s=S[0];b=extent(s)
  if '--fast' not in sys.argv:
   for j,o in enumerate(boxes):
    if ((np.minimum(b[3:],o[3:])-np.maximum(b[:3],o[:3]))<1e-6).any():continue
    tests+=1
    v=vol(BRepAlgoAPI_Common(s,solids[j]).Shape())
    if abs(v)>1.e-6:
     print('overlap',name,parts[j][0],v,flush=True)
     clashes.append([name,parts[j][0],v])
  boxes.append(b);solids.append(s)
  geo,num,bad=triangulate(name,s);wrong+=bad;count+=num
  prefix='rear' if name.startswith('rear_') else ('floor' if name.startswith('floor_') else name.split('_')[0].lower())
  info.append(dict(id=name,bounds=list(b),material=mat,volume=round(vol(s),5),triangles=num,highlightedFaces=len(geo["facets"])))
  data.append(dict(id=name,kind=prefix,material=mat,**geo))
 (out/'frame.json').write_text(json.dumps(data,separators=(',',':')))
 if '--fast' in sys.argv:return
 comp=TopoDS_Compound()
 builder=BRep_Builder();builder.MakeCompound(comp)
 for s in solids:builder.Add(comp,s)
 dest=out/'QK60HE-F.step'
 wr=STEPControl_Writer();wr.Transfer(comp,STEPControl_AsIs);wr.Write(str(dest))
 rd=STEPControl_Reader();rd.ReadFile(str(dest));rd.TransferRoots()
 bodies=list(pieces(rd.OneShape()))
 valid=sum(BRepCheck_Analyzer(o).IsValid() for o in bodies)
 print('step',len(bodies),valid,'bounds',extent(comp),'triangles',count,'time',round(time.perf_counter()-start,2))
 report=dict(bounds=list(extent(comp)),solids=len(solids),pairs=len(solids)*(len(solids)-1)//2,exact=tests,clashes=clashes,triangles=count,unmatchedNormals=wrong,step=len(bodies),stepValid=valid,parts=info)
 (out/'check.json').write_text(json.dumps(report,indent=1))
 assert len(bodies)==valid==len(solids) and not clashes and not wrong
if __name__=='__main__':run()
