"""Cycles hard-surface finish study. All positions in mm, imported assembly in metres."""
import bpy,math,sys,json,time
from mathutils import Vector,Matrix
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[5]/'EVO75S-StarGrey'
data=here/'review'
args=sys.argv[sys.argv.index('--')+1:]
kit,job=args[:2]
views=args[2:]
cams=json.loads((data/'cameras.json').read_text())
cams['common']=cams['front']
cams['overlook']=json.loads((data/'overlook.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
gpu=any(d.use for d in prefs.devices)
sc.cycles.device='GPU' if gpu else 'CPU'
print('OPTIX',gpu, 'PATH',out, flush=True)
sc.cycles.seed=35
bpy.context.preferences.filepaths.save_version=0
sc.render.use_persistent_data=True
sc.cycles.samples=96 if job=='final' else 20
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.max_bounces=7
sc.cycles.diffuse_bounces=3
sc.cycles.glossy_bounces=4
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.007 if job=='final' else .05
sc.cycles.sample_clamp_indirect=3
sc.cycles.filter_width=1.13
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=15
sc.render.resolution_percentage=100 if job=='final' else 52
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - High Contrast'
sc.view_settings.exposure=-1.93
world=sc.world=bpy.data.worlds.new('Room')
world.use_nodes=True
sky=world.node_tree.nodes.get('Background')
sky.inputs['Color'].default_value=(.895,.929,.95,1);sky.inputs['Strength'].default_value=.205
bpy.ops.import_scene.gltf(filepath=str(out/('EVO75S-'+kit+'.glb')),merge_vertices=False,import_shading='NORMALS')
bpy.context.view_layer.update()
objects=[x for x in sc.objects if x.type=='MESH']
print('MESHES',len(objects),list(bpy.data.materials.keys())[:17],flush=True)
assert len(objects)==391
zmin=min((x.matrix_world@Vector(c)).z for x in objects if x.name.startswith('07.foot.') for c in x.bound_box)
def value(bs,key,num):
 if key in bs.inputs:bs.inputs[key].default_value=num
def grain(m,bs,scale,distance,strength):
 nt=m.node_tree
 loc=nt.nodes.new('ShaderNodeNewGeometry');loc.location=(-740,-735)
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-480,-735)
 noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=1.75
 nt.links.new(loc.outputs['Position'],noise.inputs['Vector'])
 bump=nt.nodes.new('ShaderNodeBump');bump.location=(-224,-735)
 bump.inputs['Distance'].default_value=distance;bump.inputs['Strength'].default_value=strength
 nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
def variation(m,bs,scale,lo,hi):
 nt=m.node_tree
 loc=nt.nodes.new('ShaderNodeNewGeometry');loc.location=(-1100,340)
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-838,340)
 noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=1.55
 nt.links.new(loc.outputs['Position'],noise.inputs['Vector'])
 f=nt.nodes.new('ShaderNodeMapRange');f.location=(-612,340)
 f.inputs[3].default_value=lo;f.inputs[4].default_value=hi
 nt.links.new(noise.outputs['Fac'],f.inputs['Value'])
 entry=bs.inputs['Base Color']
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 mix.location=(-270,340)
 if entry.is_linked:nt.links.new(entry.links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=entry.default_value[:]
 nt.links.new(f.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],entry)
def tint(bs,r,g,b):value(bs,'Base Color',(r,g,b,1))
for m in list(bpy.data.materials):
 if not m.use_nodes:continue
 bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not bs:continue
 n=m.name
 if n in ('anod','base.bottom'):
  value(bs,'Metallic',.69);value(bs,'Coat Weight',.076);value(bs,'Coat Roughness',.36)
  grain(m,bs,7900,.000037,.48)
  variation(m,bs,8950,.665,1.285)
 elif n.startswith('satin-polymer'):
  value(bs,'IOR',1.462);value(bs,'Coat Weight',.034);value(bs,'Coat Roughness',.38)
  grain(m,bs,4780,.000039,.60)
  if any('/'+pigment+'/' in n for pigment in ['snow','azure','lemon','citrus','lime']):
   # Preserve contrast at the edge of the ink underneath the studio softbox.
   value(bs,'Specular IOR Level',.29)
   value(bs,'Coat Weight',.017)
   entry=bs.inputs['Base Color']
   if entry.is_linked:
    net=m.node_tree
    curve=net.nodes.new('ShaderNodeGamma');curve.inputs[1].default_value=1.14 if '/snow/' in n else 1.24
    curve.location=(-90,-365)
    net.links.new(entry.links[0].from_socket,curve.inputs[0])
    net.links.new(curve.outputs[0],entry)
  if kit!='StarGrey':variation(m,bs,5600,.68,1.26)
  elif '/snow/' in n:variation(m,bs,5600,.95,1.52)
  else:variation(m,bs,5600,.62,1.22)
 elif n=='halo':
  value(bs,'Coat Weight',.33);value(bs,'Coat Roughness',.18)
  value(bs,'Roughness',.24);value(bs,'Emission Strength',2.55)
 elif n in ('matrix','light'):
  value(bs,'Emission Strength',12.0 if n=='matrix' else 4.95)
 elif n.startswith(('smokedRim','darkMetal')):
  value(bs,'Metallic',.775);value(bs,'Roughness',.275)
 elif n.startswith(('matrixCover','brushed','engraving','bright','signal','slider')):
  grain(m,bs,6200,.000031,.44)
  if n.startswith(('engraving','signal','matrixCover')):
   value(bs,'Roughness',.344);value(bs,'Metallic',.655)
  variation(m,bs,7400,.64,1.24)
 elif n.startswith('mirror'):
  value(bs,'Metallic',.969)
 elif n.startswith(('rubber','sole')):
  grain(m,bs,4100,.00004,.32)
def lamp(name,pos,aim,w,h,power,tint=(1,1,1)):
 l=bpy.data.lights.new(name,'AREA')
 l.shape='RECTANGLE';l.size=w*.001;l.size_y=h*.001;l.energy=power;l.color=tint
 o=bpy.data.objects.new(name,l);sc.collection.objects.link(o)
 o.location=Vector(pos)*.001;o.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 return o
lamp('Silk',(-203,-65,303),(-47,-5,0),250,166,3.42,(1,.981,.946))
lamp('Right fill',(241,-35,200),(51,-8,8),152,191,1.11,(.912,.955,1))
lamp('Rear strip',(-55,180,174),(-52,5,4),340,39,1.24,(.96,.99,1))
lamp('Long kicker',(63,-223,58),(-7,-64,5),260,42,.225,(1,.97,.965))
lamp('Side strip',(-244,49,61),(-126,0,7),122,19,.545,(.87,.915,1))
lamp('Bevel return',(232,76,77),(110,0,5),106,31,.49,(1,.975,1))
lamp('Low rake',(62,184,48),(0,22,13),220,13,.29,(.978,.985,1))
lamp('Bottom card',(-113,-23,-220),(0,0,-12),149,228,1.46 if views==['common'] else 1.22,(.93,.96,1))
lamp('Bottom strip',(158,18,-196),(84,0,-7),18,243,.21,(1,.959,.982))
bounce=lamp('Weight rear',(-167,-223,-179),(-64,-26,-17),172,298,1.56,(1,.965,.957))
bounce.rotation_euler.rotate_axis('Z',-.448)
lip=lamp('Rear contact',(31,211,-84),(47,21,-16),216,85,1.28,(.95,.97,1))
# Reflection cards fill the gunmetal lip and recessed indicator, independently of the key light.
edge=lamp('Front silver card',(-162,-221,-4),(-70,-71,-1),183,26,.56,(1,.973,.944))
edge.data.diffuse_factor=.15
edge.rotation_euler.rotate_axis('Z',-.20)
eye=lamp('Star glint',(105,75,203),(142,-34,0),20,127,.178,(1,.984,.966))
eye.data.diffuse_factor=.14
pinstrip=lamp('Button reflection',(91,-3,181),(141,-34,0),7,94,.073,(1,.97,.95))
pinstrip.rotation_euler.rotate_axis('Z',-.45)
pinstrip.data.diffuse_factor=.09
eye.rotation_euler.rotate_axis('Z',-.49)
cover=lamp('Rear grazing light',(-75,214,-122),(-86,43,-5),124,82,1.65,(1,.97,.93))
fill=lamp('Weight softbox',(73,-204,-208),(0,0,-5),230,198,1.62 if views==['common'] else 1.26,(1,.99,.98))
fill.rotation_euler.rotate_axis('Z',-.39)
bpy.ops.mesh.primitive_plane_add(size=7,location=(0,0,zmin-.00003))
floor=bpy.context.object;floor.name='Studio | desk'
def planeMat(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 tint(bs,*color);value(bs,'Roughness',.78);value(bs,'Specular IOR Level',.04)
 return m
floor.data.materials.append(planeMat('Soft warm grey',(.225,.240,.249)))
bpy.ops.mesh.primitive_plane_add(size=7,location=(0,0,.112))
ceiling=bpy.context.object;ceiling.name='Studio | return';ceiling.data.materials.append(planeMat('Stone',(.273,.297,.314)))
# A long feathered white studio bounce just above the desk, visible in reflections.
# All coordinates use metres. The same card is shared by all front views.
def front_bounce(peak):
 bpy.ops.mesh.primitive_plane_add(size=2,location=(0,-.228,zmin+.00002))
 card=bpy.context.object
 card.scale=(.38,.158,1)
 card.name='Studio | front bounce'
 card.visible_camera=card.visible_diffuse=card.visible_transmission=card.visible_shadow=card.visible_volume_scatter=False
 mat=bpy.data.materials.new('Graduated neutral bounce')
 mat.use_nodes=True
 mat.cycles.emission_sampling='NONE'
 card.data.materials.append(mat)
 nt=mat.node_tree
 pos=nt.nodes.new('ShaderNodeTexCoord')
 sep=nt.nodes.new('ShaderNodeSeparateXYZ')
 nt.links.new(pos.outputs['Generated'],sep.inputs[0])
 falloff=nt.nodes.new('ShaderNodeValToRGB')
 ramp=falloff.color_ramp
 ramp.interpolation='B_SPLINE'
 ramp.elements[0].color=(.03,.03,.03,1)
 ramp.elements[1].color=(.04,.04,.04,1)
 stops=[(.20,.61),(.32,.720),(.475,.724),(.65,1.14),(.82,1)]
 if peak==8.5:stops=[(.20,.99),(.32,1),(.475,.57),(.65,.465),(.82,.34)]
 for x,a in stops:
  ramp.elements.new(x).color=(a,a,a,1)
 nt.links.new(sep.outputs[0],falloff.inputs[0])
 em=nt.nodes.new('ShaderNodeEmission')
 nt.links.new(falloff.outputs[0],em.inputs['Color'])
 em.inputs['Strength'].default_value=peak
 nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
 pos.location=(-950,0);sep.location=(-700,0);falloff.location=(-510,0);em.location=(-170,0)
 return card
card=front_bounce(12.98)
control=front_bounce(8.5)
control.name='Studio | reference bounce'
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object;cam.name='EVO75S'
cam.data.clip_start=.003;cam.data.clip_end=9.;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36
# The reference has a large overhead gradient travelling left to right.
# Retain the common studio for the unrolled A/B views.
portrait=lamp('Product overhead',(32,33,271),(66,-58,0),260,180,.85,(1,.997,1))
def camera(view):
 match=view=='overlook'
 portrait.hide_render=not match
 bpy.data.objects['Silk'].data.energy=2.28 if match else 3.42
 bpy.data.objects['Right fill'].data.energy=1.20 if match else 1.11
 bpy.data.objects['Rear strip'].data.energy=.63 if match else 1.24
 sc.view_settings.look='AgX - Very High Contrast' if match else 'AgX - High Contrast'
 sc.view_settings.exposure=-2.0 if match else -1.93
 f=cams[view];w=f['w'];h=f['h'];p=f['proj']
 under=view in ('bottom','rear','port')
 card.hide_render=under or view=='common';card.hide_set(True)
 control.hide_render=view!='common';control.hide_set(True)
 cover.hide_render=not under; fill.hide_render=not under
 edge.hide_render=under;eye.hide_render=under;pinstrip.hide_render=view!='star'
 floor.hide_render=under;ceiling.hide_render=not under;ceiling.hide_set(not under);floor.hide_set(under)
 bounce.hide_render=view!='rear';lip.hide_render=view not in ('rear','port')
 sc.render.resolution_x=w;sc.render.resolution_y=h
 cam.data.type='ORTHO' if f['ortho'] else 'PERSP'
 transform=Matrix.Rotation(math.radians(7),4,'X')
 M=Matrix([f['world'][i:i+4] for i in range(0,16,4)]).transposed()
 loc=transform@(M.translation-Vector((161.675,-71.71,-11)))*.001
 cam.matrix_world=Matrix.Translation(loc)@transform@M.to_3x3().to_4x4()
 cam.data.lens=18*p[0];cam.data.ortho_scale=.002/p[0]
 cam.data.shift_x=p[8]*.5;cam.data.shift_y=p[9]*h*.5/w
 bpy.context.view_layer.update()
for view in views:
 camera(view)
 start=time.time()
 sc.render.filepath=str((out/('EVO75S-'+kit+'-'+view+'.png')) if job=='final' else data/(job+'-'+kit+'-'+view+'.png'))
 bpy.ops.render.render(write_still=True)
 print('SHOT',view,round(time.time()-start,2),flush=True)
if job=='final' and kit=='StarGrey' and 'front' in views:
 camera('front')
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA'
   a.spaces.active.region_3d.view_camera_zoom=10
   a.spaces.active.overlay.show_overlays=False
 for obj in sc.objects:
  if obj.type=='LIGHT':obj.hide_set(obj.hide_render)
 bpy.ops.object.select_all(action='DESELECT')
 sc.render.filepath='//EVO75S-StarGrey-front.png'
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'EVO75S-StarGrey.blend'),compress=True)