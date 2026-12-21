import bpy,json,sys
from pathlib import Path
out=Path(__file__).resolve().parent
checks=Path(sys.argv[-1]);checks.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(out/'SOLO60-Ancore.blend'))
sc=bpy.context.scene
keys=[o for o in sc.objects if o.name.startswith('Key.')]
assert len(keys)==64
pics=[i for i in bpy.data.images if i.source=='FILE']
assert pics and all(i.packed_file for i in pics)
assert len({k.get('id')for k in keys})==64
views={}
for i,name in enumerate('top typing front left rear hero macro side bottom bridge detail profile catalog'.split(),1):
 sc.frame_set(i);bpy.context.view_layer.update()
 assert sc.camera.name==name
 assert sc.objects['Inverted table'].hide_render==(name!='bottom')
 assert sc.objects['Studio | graphite sweep'].hide_render==(name=='bottom')
 views[name]=i
report=dict(views=views,keys=len(keys),packed=len(pics),lights=len([o for o in sc.objects if o.type=='LIGHT' and o.data.type=='AREA']))
print(report)
(checks/'reopen.json').write_text(json.dumps(report,indent=2))
