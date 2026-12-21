"""Render registered key layers and a real PCB pass from the HX20-D scene.
Run from the project root with Blender -b outputs/KeycapPet/library/keyboards/EVO75/3d/hx20-led/HX20-D.blend -P .../bake.py.
"""
import bpy,json,sys,math,time
from mathutils import Matrix
from pathlib import Path
here=Path(__file__).resolve().parent
out=Path('work/relred/layers').resolve()
s=bpy.context.scene
assert s['HX_assembly']=='ALPHA-LED + EVO75 Basalt'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
s.render.use_persistent_data=True
s.cycles.use_denoising=True
s.cycles.samples=32
s.cycles.adaptive_threshold=.017
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.render.resolution_percentage=100
s.render.image_settings.compression=25
s['EVO_RGB']=0.
s['EVO_PCB']=1.0
s.update_tag()
cameras=json.loads((here.parent/'finish-b/native/cameras.json').read_text('utf-8-sig'))['basalt']
fixed=[];moving={}
def translate(n):
 return 'ContextMenu' if n=='Fn' else n
for o in s.objects:
 if o.type!='MESH': continue
 if o.name.startswith('Studio | '):
  o.visible_camera=False
  continue
 if o.hide_render or not o.visible_camera:continue
 if o.get('role')=='key': key=o.name
 elif o.get('role')=='stem':key=o.get('key')
 elif o.get('component') in ['Mouth','Core','Ruby']:key=o.parent.name
 else:
  fixed.append(o); continue
 moving.setdefault(translate(key),[]).append(o)
print('moving',len(moving),[k for k in moving if k not in [x['code'] for x in json.loads((here.parent/'builds/stock-basalt/layout.json').read_text('utf-8-sig'))['keys']]],flush=True)
assert sum(o.get('component')=='Ruby' for group in moving.values() for o in group)==46
def take(path,keys):
 if path.is_file():return
 for o in fixed:o.visible_camera=keys is None
 for code,members in moving.items():
  for o in members:o.visible_camera=keys is not None and code in keys
 bpy.context.view_layer.update()
 s.render.filepath=str(path)
 t=time.monotonic()
 bpy.ops.render.render(write_still=True)
 print('PASS',path.parent.name,path.name,round(time.monotonic()-t,2),flush=True)
for view in ['left','typing','top','front','rear']:
 camera=cameras[view]
 s.frame_set(s.timeline_markers[view].frame)
 for name in ('Studio | desk','Studio | return'):s.objects[name].visible_camera=False
 cam=s.camera
 s.render.resolution_x=camera['width']
 s.render.resolution_y=camera['height']
 P=camera['projection']
 cam.data.sensor_fit='HORIZONTAL'
 cam.data.sensor_width=36
 if camera['perspective']:
  cam.data.type='PERSP';cam.data.lens=P[0]*18
 else:
  cam.data.type='ORTHO';cam.data.ortho_scale=2/P[0]
 mat=camera['worldMatrix']
 cam.matrix_world=Matrix.Rotation(math.pi/2,4,'X') @ Matrix([mat[i:i+4] for i in range(0,16,4)]).transposed()
 groups=json.loads((here/'registration'/(view+'.json')).read_text())['groups']
 assert all(k in moving for g in groups for k in g),[k for g in groups for k in g if k not in moving]
 folder=out/view
 folder.mkdir(parents=True,exist_ok=True)
 for mode in ['red','off']:
  s['HX_Backlight']=float(mode=='red')
  s['EVO_Accent']=float(mode=='red')*.74
  s.update_tag()
  bpy.context.view_layer.update()
  assert sum(o.data.energy>0 for o in s.objects if o.name.startswith('PCB | '))==(80 if mode=='red' else 0)
  take(folder/(mode+'-case.png'),None)
  for i,g in enumerate(groups):take(folder/(mode+'-'+str(i)+'.png'),set(g))
