"""Re-open the distributed .blend, verify packed content, optical clearance and sampled travel."""
import bpy,sys,json
from pathlib import Path
sc=bpy.context.scene
names=('display.active','display.lens','pixel.0','grid.cover')
def bound(name,which):
 obj=bpy.data.objects[name]
 return which(p[2] for p in obj.bound_box)*1000
travel={}
for frame,code in [(46,'KeyG'),(62,'Space'),(75,'Enter')]:
 sc.frame_set(frame)
 objs=[o for o in sc.objects if o.get('key')==code]
 travel[code]={o.name:round(o.location.z*1000,3) for o in objs}
 for obj in objs:assert abs(obj.location.z*1000-(-3.6 if obj.get('role') in ('key','stem') else 0))<.001
sc.frame_set(1)
def separation(upper,lower):return round(bound(upper,min)-bound(lower,max),6)
data={'artifact':sc['web_source_sha256'],'components':sum(1 for o in sc.objects if o.get('role')),'travel':travel,
 'packed':sum(1 for im in bpy.data.images if im.packed_file),'LCD':separation('display.lens','display.active'),'dots':separation('grid.cover','pixel.0')}
assert data['components']==579 and data['packed']==4 and min(data['LCD'],data['dots'])>.011
print(data)
Path(sys.argv[-1]).write_text(json.dumps(data,indent=2))