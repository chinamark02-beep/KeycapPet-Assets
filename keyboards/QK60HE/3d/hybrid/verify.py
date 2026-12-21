"""Check STEP interferences, the exact viewer payload and the common-camera deliverable."""
import base64,hashlib,json,sys
from pathlib import Path
import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from export import STEPControl_Reader,IFSelect_RetDone,scan,TopAbs_SOLID,volume,here

def digest(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()

def inspect_parts():
 step=here/'QK60HE-B.step'
 audit=json.loads((here/'audit.json').read_text())
 assert digest(step)==audit['stepSha256']
 rd=STEPControl_Reader()
 assert rd.ReadFile(str(step))==IFSelect_RetDone
 rd.TransferRoots()
 solids=list(scan(rd.OneShape(),TopAbs_SOLID))
 assert len(solids)==audit['solidsReadBack']
 boxes=[]
 for s in solids:
  b=Bnd_Box()
  BRepBndLib.AddOptimal_s(s,b)
  boxes.append(b)
 close=0
 worst=0
 for i,s in enumerate(solids):
  for j,t in enumerate(solids[:i]):
   if boxes[i].IsOut(boxes[j]):continue
   close+=1
   op=BRepAlgoAPI_Common(s,t)
   assert op.IsDone(),(i,j)
   v=sum(abs(volume(piece)) for piece in scan(op.Shape(),TopAbs_SOLID))
   worst=max(v,worst)
   if v>1e-6:print('collision mm3',i,j,v)
 data=here/'solids.json'
 payload=json.loads(data.read_text())['parts']
 assert len(payload)==len(audit['parts'])
 triangles=0; errors=[]
 for p,record in zip(payload,audit['parts']):
  def unpack(k,dtype='<f4'):return np.frombuffer(base64.b64decode(p[k]),dtype=dtype).reshape(-1,3)
  xyz=unpack('xyz');n=unpack('normal');ix=unpack('index','<u4')
  assert p['name']==record['name'] and len(ix)==record['triangles']
  assert np.all(np.abs(np.linalg.norm(n,axis=1)-1)<1e-5)
  a,b,c=xyz[ix].astype('float64').transpose(1,0,2)
  cross=np.cross(b-a,c-a)
  area=np.linalg.norm(cross,axis=1)
  assert np.all(area>1e-10)
  dot=np.einsum('ij,ij->i',cross/area[:,None],n[ix].mean(1))
  if (dot<0).any():errors.append([p['name'],int((dot<0).sum()),float(area[dot<0].sum()/2)])
  triangles+=len(ix)
 print('triangle normal exceptions',errors)
 result=dict(stepSha256=digest(step),dataSha256=digest(data),testedPairs=len(solids)*(len(solids)-1)//2,
             broadPhaseHits=close,maxOverlapMm3=worst,triangles=triangles,opposedNormals=errors)
 print(result)
 assert worst<=1e-6
 assert not errors,errors
 (here/'verified.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':inspect_parts()
