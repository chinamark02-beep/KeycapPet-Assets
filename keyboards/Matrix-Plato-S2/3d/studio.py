"""Blender 4.5 Cycles, camera-visible case, real caps retained for indirect light."""
import bpy,sys
from mathutils import Vector,Matrix
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cameras import *
import coating
out,spp,percent,layer,colors,views=sys.argv[sys.argv.index('--')+1:]
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
def setup(color):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 bpy.ops.import_scene.gltf(filepath=str(HERE/'models'/('plato-flower-'+color+'.glb')),import_pack_images=True)
 sc.render.engine='CYCLES';sc.render.film_transparent=True
 sc.cycles.samples=int(spp);sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
 sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
 sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.075
 sc.cycles.sample_clamp_indirect=3;sc.cycles.filter_width=1.1;sc.cycles.seed=38
 sc.render.use_persistent_data=True
 sc.render.resolution_x=1680;sc.render.resolution_y=720;sc.render.resolution_percentage=int(percent)
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.compression=20
 sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=-.32
 sc.world=bpy.data.worlds.new('Eggshell cyclorama');sc.world.use_nodes=True
 sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.98,.98,1.,1)
 sc.world.node_tree.nodes['Background'].inputs[1].default_value=.43
 coating.pass_setup(sc)
 for mat in bpy.data.materials:
  if not mat.use_nodes:continue
  nt=mat.node_tree
  bs=next((b for b in nt.nodes if b.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  if mat.name.startswith('pbt-dye-sub'):
   bs.inputs['Specular IOR Level'].default_value=.21
   continue
  if mat.name in ('Ceramic coat','CNC return','Lower case'):
   coating.apply(mat,bs,color)
  elif mat.name in ('Satin aluminium','Palladium'):
   noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-640,70)
   noise.inputs['Scale'].default_value=4950;noise.inputs['Detail'].default_value=1.6
   loc=nt.nodes.new('ShaderNodeNewGeometry');loc.location=(-860,200)
   nt.links.new(loc.outputs['Position'],noise.inputs['Vector'])
   bump=nt.nodes.new('ShaderNodeBump');bump.location=(-250,100)
   bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.000039
   nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
   bs.inputs['Specular IOR Level'].default_value=.315
   bs.inputs['Coat Weight'].default_value=.046;bs.inputs['Coat Roughness'].default_value=.40
 def light(tag,p,a,b,w,c):
  d=bpy.data.lights.new(tag,'AREA');d.shape='RECTANGLE';d.size=a;d.size_y=b;d.energy=w;d.color=c
  o=bpy.data.objects.new(tag,d);sc.collection.objects.link(o);o.location=p
  o.rotation_euler=(Vector((0,0,.018))-o.location).to_track_quat('-Z','Y').to_euler()
 light('Silk / left',(-.19,.16,.43),.475,.28,1.72,(1.,.973,.952))
 light('Front bounce',(.24,-.32,.16),.52,.21,.54,(.91,.955,1))
 light('Rear strip',(.08,.26,.13),.46,.058,.94,(1,.98,.97))
 light('Edge card',(-.41,-.08,.21),.35,.16,.235,(.98,.975,1.))
 light('Weight reflector',(-.12,-.12,-.39),.46,.30,1.3,(1,.969,.94))
 light('Weight strip',(.32,.16,-.25),.48,.14,.73,(.92,.94,1))
 # Block the two underside softboxes during the four upper views.
 # Let the lower edge of the curved wall reflect the tabletop instead.
 bpy.ops.mesh.primitive_plane_add(size=2.8,location=(0,0,-.0006))
 card=bpy.context.object;card.name='Table | negative fill'
 card.visible_camera=False
 grey=bpy.data.materials.new('Dark studio card');grey.use_nodes=True
 grey.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.14,.14,.14,1.)
 card.data.materials.append(grey)
 # Key the studio at the same frame markers as the cameras. No Python
 # drivers or script permissions are required to use the saved scene.
 sc.frame_start=1;sc.frame_end=len(VIEWS)
 for frame,view in enumerate(VIEWS,1):
  m,_,width,distance=camera(view)
  data=bpy.data.cameras.new(view);obj=bpy.data.objects.new(view,data);sc.collection.objects.link(obj)
  data.clip_start=.01;data.clip_end=10.;data.sensor_fit='HORIZONTAL'
  if view=='top':data.type='ORTHO';data.ortho_scale=2*width
  else:data.lens=data.sensor_width*distance/(2*width)
  obj.matrix_world=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))@Matrix(m.tolist())
  sc.timeline_markers.new(view,frame=frame).camera=obj
  card.hide_render=(view=='rear')
  card.keyframe_insert(data_path='hide_render',frame=frame)
 sc.frame_set(VIEWS.index('left')+1)
 sc.camera=bpy.data.objects['left'];sc.render.filepath='//'+color+'.png'
 if layer=='save':
  bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/(color+'.blend')),compress=True)
 if layer=='case':
  for obj in sc.objects:
   if obj.name.startswith('Key.'):obj.visible_camera=False
 return sc
for color in colors.split(','):
 sc=setup(color)
 for view in views.split(','):
  if view=='none':continue
  sc.frame_set(VIEWS.index(view)+1)
  sc.camera=bpy.data.objects[view]
  bpy.context.view_layer.update()
  if bool(bpy.data.objects['Table | negative fill'].hide_render)!=(view=='rear'):
   raise RuntimeError('Tabletop must only be removed for the underside')
  sc.render.filepath=str(out/(color+'-'+view+'-'+layer+'.png'))
  bpy.ops.render.render(write_still=True)
