import bpy,json
from pathlib import Path
s=bpy.context.scene
images=[i for i in bpy.data.images if i.users and i.source=='FILE']
report=dict(meshes=sum(o.type=='MESH' and not o.name.startswith('Studio |') for o in s.objects),
 keys=sum(o.get('role')=='key' for o in s.objects),
 externalTextures=[i.name for i in images if not i.packed_file],
 includedTextures=len(images),camera=s.camera.name,projection=s.camera.data.type,
 resolution=[s.render.resolution_x,s.render.resolution_y],samples=s.cycles.samples,engine=s.render.engine)
print('REOPEN',report,flush=True)
assert report['keys']==80 and report['meshes']==391
assert len(images)>=160 and not report['externalTextures']
assert report['resolution']==[2560,1350] and report['projection']=='PERSP'
(Path(__file__).resolve().parent/'review/reopen.json').write_text(json.dumps(report,indent=2),'utf8')
