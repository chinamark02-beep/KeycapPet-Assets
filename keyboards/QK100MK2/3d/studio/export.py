from solid import *
from optics import lcd, matrix, bar, rgb, assemble
import sys
from itertools import combinations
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
regions,main=shell()
assemble(lcd,"screen");assemble(matrix,"screen");assemble(bar,"num");assemble(rgb,"main")
complete='--top' not in sys.argv
if complete:
 import lower
 lower.build()
def check():
 data={n:shape(s) for n,_,s in parts}
 assert len(data)==len(parts)
 overlaps=[];tested=0
 for (n,_,a),(m,_,b) in combinations(parts,2):
  sa,sb=data[n],data[m]
  if np.any(np.minimum(sa[3:],sb[3:])-np.maximum(sa[:3],sb[:3])<=1e-6):continue
  tested+=1
  inter=BRepAlgoAPI_Common(a,b)
  assert inter.IsDone()
  v=vol(inter.Shape())
  if v>1e-6:overlaps.append([n,m,v])
 print('Check',len(parts),tested,overlaps,flush=True)
 assert not overlaps
 out=TopoDS_Compound();builder=BRep_Builder();builder.MakeCompound(out)
 for _,_,s in parts:builder.Add(out,s)
 writer=STEPControl_Writer()
 writer.Transfer(out,STEPControl_AsIs)
 fp=str(root/'QK100Mk2-studio.step')
 assert writer.Write(fp)==IFSelect_RetDone
 reader=STEPControl_Reader()
 assert reader.ReadFile(fp)==IFSelect_RetDone
 reader.TransferRoots()
 model=reader.OneShape()
 assert BRepCheck_Analyzer(model).IsValid()
 n=len(list(items(model,TopAbs_SOLID)))
 assert n==len(parts)
 return dict(stepSolids=n,stepValid=True,volumeChecks=tested,overlaps=overlaps,
             envelope=shape(model).round(5).tolist(),scope='exterior fit, no keycaps, switches or internal electronics' if complete else 'upper only')
report=check()
out=[dict(name=n,mat=m,box=shape(s).round(5).tolist(),**mesh(s)) for n,m,s in parts]
(root/'panel.json').write_text(json.dumps(dict(dx=DX,regions=regions,main=main,parts=out),separators=(',',':')),'utf8')
report['sha256']={s:hashlib.sha256((root/s).read_bytes()).hexdigest() for s in ['QK100Mk2-studio.step','panel.json','layout.json','datums.py','layout.py','solid.py','export.py','optics.py']+(['lower.py'] if complete else [])}
(root/'check.json').write_text(json.dumps(report,indent=2),'utf8')
print(report)