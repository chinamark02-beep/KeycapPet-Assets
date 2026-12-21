"""Blender 4.5.9 Cycles | SOLO63. Units in studio mm."""
import sys,bpy
from mathutils import Vector,Matrix
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cameras import *
from lacquer import finish
out,spp,width,views,*args=sys.argv[sys.argv.index('--')+1:]
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(HERE/'SOLO60-Ancore.glb'),merge_vertices=False,import_shading='NORMALS',import_pack_images=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.001
sc.render.use_stamp_filename=False
sc.render.engine='CYCLES';sc.cycles.device='CPU'
sc.cycles.samples=int(spp);sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.039
sc.cycles.sample_clamp_indirect=5;sc.cycles.filter_width=1.12;sc.cycles.seed=357
sc.render.use_persistent_data=True
sc.render.resolution_x=int(width);sc.render.resolution_y=round(int(width)*720/1680);sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=30
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.14
sc.world=bpy.data.worlds.new('White bay');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.83,.851,.915,1);bg.inputs[1].default_value=.19
for obj in list(sc.objects):
 if obj.type!='MESH':continue
 obj.location*=1000
 if obj.data.users>1:obj.data=obj.data.copy()
 obj.data.transform(Matrix.Scale(1000,4))
 if obj.name.startswith('Key.'):continue
 if obj.name.startswith(('30 /','41 /','42 /','43 /','44 /','45 /','40 /','20 /','21 /','23 /','05 /','04 /','02 /','03 /','Base')):
  b=obj.modifiers.new('Machined edge','BEVEL');b.width=.115;b.segments=3;b.limit_method='ANGLE';b.angle_limit=.46
  b.harden_normals=True
bpy.data.orphans_purge(do_recursive=True)
for mat in list(bpy.data.materials):
 if not mat.users or not mat.use_nodes:continue
 if mat.name.startswith('metallic-lacquer'):finish(mat);continue
 nt=mat.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not bs:continue
 if mat.name.startswith(('Anodised','Graphite','Base','Black CNC','Nickel','Gunmetal','Silver carbon')):
  ano=mat.name.startswith('Anodised')
  tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-1080,-300)
  noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-880,-300)
  noise.inputs['Scale'].default_value=7.75 if ano else 6.7;noise.inputs['Detail'].default_value=1.7
  nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-380,-385)
  bump.inputs['Strength'].default_value=.165 if ano else .205
  bump.inputs['Distance'].default_value=.028 if ano else .043
  nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
  rs=nt.nodes.new('ShaderNodeMapRange');rs.location=(-485,-110)
  r=bs.inputs['Roughness'].default_value
  rs.inputs[3].default_value=r-.062;rs.inputs[4].default_value=r+.062
  nt.links.new(noise.outputs['Fac'],rs.inputs[0]);nt.links.new(rs.outputs[0],bs.inputs['Roughness'])
  bs.inputs['Specular IOR Level'].default_value=.28
  if ano:bs.inputs['Coat Weight'].default_value=.032;bs.inputs['Coat Roughness'].default_value=.397
import lights
floor=lights.floor
surface=floor.data.materials[0].node_tree.nodes.get('Principled BSDF')
surface.inputs['Base Color'].default_value=(.76,.755,.785,1.)
lights.light('High sweep',(59,245,348),(0,103,4),(680,285),1.24,(.946,.953,1.)).visible_glossy=False
sc.objects['Shoulder strip'].data.materials[0].node_tree.nodes.get('Emission').inputs['Strength'].default_value=5.7
sc.objects['Return • palm'].data.materials[0].node_tree.nodes.get('Emission').inputs['Strength'].default_value=.39
sc.objects['Front fill'].data.energy*=.72
sc.objects['Cool edge'].data.energy*=.74
floor.scale*=4
bpy.ops.mesh.primitive_plane_add(size=5200,location=(0,0,39.38))
backdrop=bpy.context.object;backdrop.name='Inverted table'
backdrop.data.materials.append(floor.data.materials[0])
lights.lower.append(backdrop)
lights.lower.append(lights.light('Underside fill',(168,92,-267),(0,0,-14),(338,260),.41,(.98,.99,1.)))
# Extra separation around the dark quick-release links.
lights.light('Lower left fill',(-277,-139,115),(-120,-15,13),(240,155),.129,(.89,.94,1.))
R=Matrix.Rotation(math.pi/2,4,'X')
cameras={}
for name in VIEWS:
 data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);sc.collection.objects.link(obj)
 data.clip_start=.2;data.clip_end=6000;data.sensor_fit='HORIZONTAL'
 a,_,w,d=camera(name)
 if name=='top':data.type='ORTHO';data.ortho_scale=2*w*1000
 else:data.lens=data.sensor_width*d/(2*w)
 mat=R@Matrix(a.tolist());mat.translation*=1000
 obj.matrix_world=mat
 if name in ('macro','hero','side','rear'):
  center,delta,lens,roll={
   'macro':((-92,-7,17),(-97,-92,90),54,-12),
   'hero':((0,0,19),(-234,-356,365),52,14),
   'side':((-149,0,19),(-285,-8,33),73,0),
   'rear':((0,0,17),(195,405,151),46,-7)}[name]
  obj.location=Vector(center)+Vector(delta)
  lights.aim(obj,center);obj.rotation_euler.rotate_axis('Z',math.radians(roll));data.lens=lens
 cameras[name]=obj
for name in ['bottom','bridge','detail','profile','catalog']:
 data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);sc.collection.objects.link(obj);data.sensor_fit='HORIZONTAL';data.clip_end=6000
 target,off,lens,roll={'bottom':((0,0,5),(-15,163,-585),52,3),'bridge':((0,50,16),(42,170,47),36,-4),'detail':((80,-17,24),(72,-172,155),44,17),'profile':((-145,0,20),(-293,-82,99),47,-4),'catalog':((0,0,20),(0,-445,1102),127,0)}[name]
 obj.location=Vector(target)+Vector(off);lights.aim(obj,target);obj.rotation_euler.rotate_axis('Z',math.radians(roll));data.lens=lens;cameras[name]=obj
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(p) for o in sc.objects if o.type=='MESH' and o!=floor and o not in lights.lower+lights.upper for p in o.bound_box]
for name in ('hero','rear','bottom'):
 c=cameras[name]; inv=c.matrix_world.inverted();local=[inv@p for p in pts]
 extent=max(max(abs(p.x),abs(p.y)*1680/720)/-p.z for p in local)
 c.data.lens=.931*18/extent
frames={name:i+1 for i,name in enumerate(cameras)}
sc.frame_start=1;sc.frame_end=len(frames)
for view,frame in frames.items():
 sc.timeline_markers.new(view,frame=frame).camera=cameras[view]
 bottom=view=='bottom'
 for o in lights.upper+lights.lower:
  o.hide_render=bottom if o in lights.upper else not bottom
  o.keyframe_insert(data_path='hide_render',frame=frame)
 sc.render.film_transparent=False
 sc.render.keyframe_insert(data_path='film_transparent',frame=frame)
def select(name):
 sc.frame_set(frames[name]);sc.camera=cameras[name]
 sc.render.image_settings.color_mode='RGBA' if name=='bottom' else 'RGB'
 bpy.context.view_layer.update()
 assert floor.hide_render==(name=='bottom')
select('left')
if 'save' in args:
 bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_end=6500;v.overlay.show_overlays=False
   v.region_3d.view_perspective='CAMERA';v.region_3d.view_distance=314;v.shading.color_type='TEXTURE'
 sc.render.filepath='//renders/SOLO-'
 sc.render.image_settings.color_mode='RGBA'
 bpy.ops.file.pack_all()
 for img in bpy.data.images:
  if img.packed_file:img.filepath_raw='//textures/'+bpy.path.clean_name(img.name)+'.png'
 bpy.context.preferences.filepaths.save_version=0
 for screen in bpy.data.screens:
  for area in screen.areas:
   for space in area.spaces:
    if space.type=='FILE_BROWSER' and space.params:space.params.directory=b'//'
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'SOLO60-Ancore.blend'),compress=True)
for v in views.split(','):
 if v=='skip':continue
 select(v);sc.render.filepath=str(out/(v+'.png'))
 bpy.ops.render.render(write_still=True);print('DONE',v,flush=True)
