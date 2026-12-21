"""Bake static surfaces directly from the approved Cycles scenes at desktop sprite projections."""
import bpy, json, math, sys
from mathutils import Matrix
from pathlib import Path
here=Path(__file__).resolve().parent
cameras=json.loads((here/'cameras.json').read_text('utf-8-sig'))
src=Path('outputs/EVO75-Finish-B/blend').resolve()
target=Path('work/evo-b-app/plates').resolve()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for code in args or cameras:
 label='EVO75-'+code+'-stock'
 bpy.ops.wm.open_mainfile(filepath=str(src/(label+'.blend')),load_ui=False)
 s=bpy.context.scene
 assert s['fit']==label and s['finish_revision']=='EVO75 / B'
 s.render.film_transparent=True
 s.render.image_settings.file_format='PNG'
 s.render.image_settings.color_mode='RGBA'
 s.render.image_settings.color_depth='8'
 s.render.resolution_percentage=100
 # Keep key occlusion and bounced light, while the original 7-step atlases draw all moving parts.
 movable=[o for o in s.objects if o.get('role') in ('key','stem')]
 assert len(movable)==168,len(movable)
 for o in movable+[s.objects['Studio | desk'],s.objects['Studio | return']]:
  o.visible_camera=False
 for name,m in cameras[code].items():
  mark=s.timeline_markers[name]
  s.frame_set(mark.frame)
  cam=s.camera
  assert cam==mark.camera
  w,h=m['width'],m['height']
  s.render.resolution_x=w;s.render.resolution_y=h
  cam.data.sensor_fit='HORIZONTAL'
  cam.data.sensor_width=36.
  P=m['projection']
  assert abs(P[5]-P[0]*w/h)<1e-5 and P[8]==P[9]==0
  if m['perspective']:
   cam.data.type='PERSP';cam.data.lens=P[0]*18
  else:
   cam.data.type='ORTHO';cam.data.ortho_scale=2/P[0]
  mat=m['worldMatrix']
  cam.matrix_world=Matrix.Rotation(math.pi/2,4,'X') @ Matrix([mat[i:i+4] for i in range(0,16,4)]).transposed()
  bpy.context.view_layer.update()
  f=target/code/(name+'.png')
  f.parent.mkdir(parents=True,exist_ok=True)
  s.render.filepath=str(f)
  bpy.ops.render.render(write_still=True)
  print('BAKED',code,name,flush=True)
