"""Import the web assembly verbatim. No remeshing or separate illustrative keyboard."""
import bpy,sys,base64,json,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from math import sin,cos
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
size=int(args[1])
out=Path(__file__).resolve().parents[6]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.fps=30
scene.frame_end=90
scene.cycles.samples=8 if size<1500 else 36
scene.cycles.use_denoising=True
scene.cycles.max_bounces=7
scene.cycles.sample_clamp_indirect=4.
scene.cycles.seed=18
scene.render.film_transparent=False
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.view_settings.look='None'
scene.view_settings.exposure=-1.65
try:
 pref=bpy.context.preferences.addons['cycles'].preferences
 backend='CUDA' if 'cuda' in args else 'OPTIX'
 pref.compute_device_type=backend
 pref.refresh_devices()
 for d in pref.devices:
  d.use=d.type==backend
  print('render device',d.name,d.use)
 if any(d.use for d in pref.devices):scene.cycles.device='GPU'
except Exception as err:print(err)
world=bpy.data.worlds.new('Neutral bounce')
world.use_nodes=True
bg=world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.94,.77,.78,1)
bg.inputs[1].default_value=.152
scene.world=world
collections={}
for k,desc in [('shell','01 • Shell, inserts and display'),('caps','02 • Keycaps'),('fixed','03 • Housings, stabilizers and wire'),('moving','04 • Sliders'),('plate','05 • Plate'),('lights','06 • Photographic studio')]:
 c=bpy.data.collections.new(desc)
 scene.collection.children.link(c)
 collections[k]=c
def create(name,data,f='lights'):
 obj=bpy.data.objects.new(name,data)
 collections[f].objects.link(obj)
 return obj
mats={}
def material(d,i):
 role=d['role']
 name=d.get('name') or role
 m=bpy.data.materials.new(name)
 m.use_nodes=True
 g=m.node_tree
 nodes=g.nodes
 bs=nodes['Principled BSDF']
 bs.location=(130,110)
 output=nodes['Material Output']
 output.location=(590,100)
 def add(kind,x,y):
  node=nodes.new('ShaderNode'+kind)
  node.location=(x,y)
  return node
 connect=g.links.new
 rgb=tuple(d['color'])+(1,)
 if role=='pink':rgb=(.925,.823,.847,1)
 bs.inputs['Base Color'].default_value=rgb
 bs.inputs['Metallic'].default_value=d.get('metal',0)
 bs.inputs['Roughness'].default_value=d.get('rough',.44)
 if role in ('glass','tinted'):
  bs.inputs['Base Color'].default_value=(.008,.006,.01,1)
  trans=add('BsdfTransparent',110,-200)
  mix=add('MixShader',425,120)
  mix.inputs[0].default_value=.044 if role=='glass' else .144
  connect(trans.outputs[0],mix.inputs[1])
  connect(bs.outputs[0],mix.inputs[2])
  connect(mix.outputs[0],output.inputs['Surface'])
 if 'map' in d:
  tex=add('TexImage',-260,310)
  tex.image=bpy.data.images.load(str(root/d['map']),check_existing=True)
  connect(tex.outputs['Color'],bs.inputs['Base Color'])
  if role=='display':
   em=add('Emission',130,-260)
   em.inputs['Strength'].default_value=3.36
   connect(tex.outputs['Color'],em.inputs['Color'])
   connect(em.outputs[0],output.inputs['Surface'])
  if role=='label':connect(tex.outputs['Alpha'],bs.inputs['Alpha'])
 if role=='key':
  bs.inputs['Roughness'].default_value=.418
  bs.inputs['Specular IOR Level'].default_value=.166
  # Mild pressure shadow on recessed profiles. Keep the ink in the albedo channel.
  ao=add('AmbientOcclusion',-612,10)
  ao.inputs['Distance'].default_value=.0105
  mul=add('MixRGB',-75,-76)
  mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.73
  warm=add('ValToRGB',-410,-50)
  warm.color_ramp.elements[0].color=(.92,.38,.35,1)
  warm.color_ramp.elements[1].color=(1.,1.,1.,1.)
  connect(ao.outputs['AO'],warm.inputs['Fac'])
  occluded=add('MixRGB',-215,-306);occluded.blend_type='MULTIPLY'
  occluded.inputs[0].default_value=1.
  connect(ao.outputs['Color'],occluded.inputs[1])
  connect(warm.outputs[0],occluded.inputs[2])
  connect(occluded.outputs[0],mul.inputs[1])
  connect(tex.outputs['Color'],mul.inputs[2])
  pigment=add('Gamma',-138,182)
  pigment.inputs['Gamma'].default_value=1.24
  connect(mul.outputs[0],pigment.inputs['Color'])
  connect(pigment.outputs[0],bs.inputs['Base Color'])
  bs.inputs['Coat Weight'].default_value=.032
  bs.inputs['Coat Roughness'].default_value=.35
 if role in ('wire','plate','switch','stem'):
  col=add('VertexColor',-230,320)
  col.layer_name='Resin'
  connect(col.outputs['Color'],bs.inputs['Base Color'])
 if role in ('emitter','lamp'):
  bs.inputs['Emission Color'].default_value=rgb
  bs.inputs['Emission Strength'].default_value=4.25 if rgb[0]>.5 else .14
 if role in ('key','pink','rose','satin','silk','rubber','foil'):
  coord=add('TexCoord',-852,-180)
  noise=add('TexNoise',-650,-180)
  bump=add('Bump',-295,-100)
  noise.inputs['Scale'].default_value=11250 if role=='key' else 14500
  noise.inputs['Detail'].default_value=1.
  bump.inputs['Distance'].default_value=.000009
  bump.inputs['Strength'].default_value=.21 if role=='key' else .165
  connect(coord.outputs['Object'],noise.inputs['Vector'])
  connect(noise.outputs['Fac'],bump.inputs['Height'])
  connect(bump.outputs['Normal'],bs.inputs['Normal'])
 mats[int(i)]=m
a=json.loads((root/'assembly.json').read_text())
for i,d in a['mats'].items():material(d,i)
geos=json.loads((root/'meshes.json').read_text())
def buf(raw,t='f'):return np.frombuffer(base64.b64decode(raw),dtype=t)
built={}
def mesh(o):
 k=o['mesh']
 if k in built:return built[k]
 data=geos[k]
 p=buf(data['p']).reshape(-1,3)*.001
 # Coincident transparent bottom triangles and luminous faces cause a dark
 # diagonal on transmission rays. Leave 12 microns of optical clearance,
 # holding the visible top outline and all emitter transforms unchanged.
 if o['name'] in ('display.lens','grid.cover'):
  p[:,2]=np.maximum(p[:,2],p[:,2].min()+.000012)
 tr=(buf(data['i'],'I') if data['i'] else np.arange(len(p))).reshape(-1,3)
 me=bpy.data.meshes.new(o['name'])
 me.from_pydata(p.tolist(),[],tr.tolist())
 me.update()
 if data['uv']:
  uv=buf(data['uv']).reshape(-1,2)[tr.ravel()]
  me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
 if data['c'] and o['family']!='caps':
  col=np.ones((len(p),4),dtype='f')
  col[:,:3]=buf(data['c']).reshape(-1,3)
  me.color_attributes.new(name='Resin',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',col.ravel())
 if data['n']:
  me.polygons.foreach_set('use_smooth',np.ones(len(tr),dtype=bool))
  me.normals_split_custom_set_from_vertices(buf(data['n']).reshape(-1,3).tolist())
 me.materials.append(mats[o['material']])
 built[k]=me
 return me
caps={}
times={'KeyQ':7,'KeyK':16,'Digit1':25,'Digit0':34,'KeyG':44,'KeyH':52,'Space':60,'Enter':73}
for o in a['objs']:
 obj=create(o['name'],mesh(o),o['family'])
 v=np.array(o['matrix'],dtype=float).reshape(4,4).T
 v[:3,3]*=.001
 obj.matrix_world=Matrix(v.tolist())
 code=o['key']
 obj['key']=code
 obj['role']=o['role']
 if o['family']=='caps':caps[code]=obj
 if code in times and o['family'] in ('caps','moving'):
  z=obj.location.z
  for offset,delta in [(0,0),(2,-.0036),(4,-.0036),(7,0)]:
   obj.location.z=z+delta
   obj.keyframe_insert(data_path='location',index=2,frame=times[code]+offset)
for code,fi in times.items():scene.timeline_markers.new(code,frame=fi)
scene.frame_set(1)
scene['web_source_sha256']=a['artifact']
def light(name,rel,w,h,power,col):
 data=bpy.data.lights.new(name,'AREA')
 data.shape='RECTANGLE';data.size=w*.001;data.size_y=h*.001
 data.energy=power;data.color=col
 obj=create(name,data)
 obj.location=Vector((.2075,-.0654,0))+Vector(rel)*.001
 obj.rotation_euler=(-Vector(rel)).to_track_quat('-Z','Y').to_euler()
light('Left silk',(-217,-131,347),357,230,2.28,(1.,.957,.93))
light('Cool return',(243,-54,213),200,230,1.27,(.94,.958,1.))
light('Top stripe',(-108,221,214),458,110,2.44,(1.,.949,.948))
light('Edge highlight',(-322,40,100),75,278,.66,(1.,.83,.858))
light('Reflector | trim',(148,139,213),79,136,.53,(1.,.974,.98))
me=bpy.data.meshes.new('Sweep')
me.from_pydata([(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[],[(0,1,2,3)])
floor=create('Studio sweep',me)
floor.location=(.2075,-.0654,-.0234);floor.rotation_euler.x=-.12217
material(dict(role='Backdrop',color=[.379,.305,.321],rough=.82),500)
me.materials.append(mats[500])
shots={'Hero':(207.5,65.4,-5,449,172,.404917,.440578),
 'Cluster':(354,62,0,154,135,.32,.53),
 'Switch':(121,67,-2,96,54,-.33,.57),
 'Stabilizer':(25.44,96.65,-3,60,31,-.102,.154),
 'Type':(207.5,64,-5,445,182,0,.56)}
for name,(x,y,z,w,h,yaw,tilt) in shots.items():
 cam=create(name,bpy.data.cameras.new(name))
 cam.data.type='ORTHO';cam.data.ortho_scale=w/1000
 cam.data.clip_start=.001;cam.data.clip_end=3.
 aim=Vector((sin(yaw),-cos(yaw)*sin(tilt),cos(yaw)*cos(tilt)))
 up=Vector((0,cos(tilt),sin(tilt)))
 cam.location=Vector((x,-y,z))*.001+aim*.651
 cam.rotation_euler=Matrix([up.cross(aim),up,aim]).transposed().to_euler()
scene.camera=bpy.data.objects['Hero']
scene.render.resolution_x=size
scene.render.resolution_y=round(size*172/449)
for ob in scene.objects:ob.select_set(False)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.clip_start=.0005
   space.overlay.show_overlays=False
   space.region_3d.view_perspective='CAMERA'
   space.shading.color_type='TEXTURE'
   space.shading.light='STUDIO'
   space.shading.show_cavity=True
   space.shading.cavity_type='WORLD'
scene.render.filepath='//QK100Mk2-frames/'
if 'save' in args:
 bpy.ops.file.pack_all()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'QK100Mk2-03.blend'),compress=True)
for name in args[2:]:
 if name not in shots:continue
 scene.camera=bpy.data.objects[name]
 w,h=shots[name][3:5]
 scene.render.resolution_x=size
 scene.render.resolution_y=round(size*h/w)
 for code in ('KeyR','KeyT','KeyY','KeyF','KeyG','KeyH'):caps[code].hide_render=name=='Switch'
 caps['ShiftLeft'].hide_render=name=='Stabilizer'
 scene.render.filepath=str((out/('QK100Mk2-03-'+name+'.png')) if 'publish' in args else (root/(name+'.png')))
 bpy.ops.render.render(write_still=True)
