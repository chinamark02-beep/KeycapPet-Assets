"""Read final projection data, check the four independent designed strokes in OCCT."""
from solid import *
from optics import lcd, matrix, rgb, assemble
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
assemble(lcd,"screen");assemble(matrix,"screen");assemble(rgb,"main")
geo={name:s for name,_,s in parts}
bounds={n:shape(s) for n,s in geo.items()}
meta=json.loads((root/'panel.json').read_text())
checks=json.loads((root/'check.json').read_text())
for path,sha in checks['sha256'].items():assert hashlib.sha256((root/path).read_bytes()).hexdigest()==sha
for part in meta['parts']:
 if part['name'] in geo:assert np.allclose(part['box'],bounds[part['name']],atol=1e-5,rtol=0)
results={}
strokes={'control.0':.48,'control.1':.48,'grid.pill':.34,'rgb.button':.41}
js=(root/'view.js').read_text(encoding='utf8')
for key,travel in strokes.items():
 assert ("'"+key+"':"+str(travel)[1:]) in js
 checks=0;worst=0
 for factor in (.25,.50,.75,1.0):
  x=gp_Trsf();x.SetTranslation(gp_Vec(0,0,-travel*factor))
  tool=BRepBuilderAPI_Transform(geo[key],x,True).Shape()
  bb=shape(tool)
  for obj,solid in geo.items():
   if obj==key:continue
   r=bounds[obj]
   if min(np.minimum(bb[3:],r[3:])-np.maximum(bb[:3],r[:3]))< -1e-6:continue
   inter=BRepAlgoAPI_Common(tool,solid);assert inter.IsDone()
   worst=max(worst,vol(inter.Shape()));checks+=1
 results[key]=dict(travel=travel,checks=checks,worst=worst)
 assert worst<1e-6 and checks
print(results)
(root/'travel.json').write_text(json.dumps(results,indent=2),encoding='utf8')