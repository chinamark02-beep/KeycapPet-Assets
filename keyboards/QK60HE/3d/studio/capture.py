"""Blender 4.5 LTS. Open the approved Press.blend and run with -- CACHE [CAMERAS].
Only camera-ray visibility changes for the isolation passes. Preserve the full
assembly's shadows, reflected cards, key legends and per-material scattering.
"""
from pathlib import Path
import bpy, numpy as np, json, struct, sys, time, os, hashlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
s=bpy.context.scene
s.frame_set(1)
objects=bpy.data.objects
source=Path(bpy.data.filepath)
fingerprint=hashlib.sha256(source.read_bytes()).hexdigest()
layout=Path(__file__).resolve().parent.parent/'builds/stock-frost/layout.json'
keys=json.loads(layout.read_text(encoding='utf8'))['keys']
assert len(keys)==61
pairs=[(objects['F cap '+k['code']],objects['F box '+k['code']]) for k in keys]
motion={}
for i,pair in enumerate(pairs,1):
 for o in pair:
  o.animation_data_clear()
  assert abs(o.location.z)<1e-4
  for c in o.children:motion[c.name]=i
ground=objects['Ground']
ground.visible_camera=False
s.render.film_transparent=True
s.render.resolution_x=W=1680
s.render.resolution_y=H=944
s.render.resolution_percentage=100
s.render.use_border=False
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.compression=12
s.render.image_settings.color_depth='8'
s.cycles.use_adaptive_sampling=False
s.cycles.use_animated_seed=False
prefs=bpy.context.preferences.addons['cycles'].preferences
if os.getenv('QK_DEVICE','OPTIX')=='CPU':
 s.cycles.device='CPU'
 s.cycles.denoiser='OPENIMAGEDENOISE'
else:
 prefs.compute_device_type='OPTIX'
 prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='OPTIX'
 assert any(d.use for d in prefs.devices)
 s.cycles.device='GPU'
 s.cycles.denoiser='OPTIX'
travel=3.4
def pose(f):
 for pair in pairs:
  for o in pair:o.location.z=-travel*f/6
 bpy.context.view_layer.update()
def kind(o):
 if o.name in motion:return 9
 if o.name.startswith('floor_side_tab'):return 5
 if o.name.startswith('Mount_plate_edge'):return 4
 if o.name in ['Mount_cutouts','Mount_lightguide']:return 2
 if o.parent and o.parent.name.startswith('F housing '):return 3
 return 1
def geometry(cam,folder,view):
 dg=bpy.context.evaluated_depsgraph_get()
 P=cam.calc_matrix_camera(dg,x=W,y=H)
 (folder/'zfar.txt').write_text(str(-P[2][2] if cam.data.type=='PERSP' else 0))
 M=np.array(P@cam.matrix_world.inverted())
 def proj(matrix,vs):
  q=vs@(M@matrix).T
  q=q[:,:3]/q[:,3:]
  q[:,0]=(q[:,0]+1)*(.5*W)
  q[:,1]=(1-q[:,1])*(.5*H)
  return q
 # Board frame in mm at the neutral cap origin. Y points towards the user.
 basis=pairs[0][0].parent.matrix_world.copy()
 board=np.array(basis)@np.array([[1,0,0,0],[0,-1,0,2],[0,0,1,0],[0,0,0,1]])
 cams=dict(camera=view,source=fingerprint,width=W,height=H,clip=(M@board).tolist(),travel=travel,
           origins=[],bounds=[],keys=[k['code'] for k in keys])
 if view=='left':cams.update(left_receipt)
 for k,(p,_) in zip(keys,pairs):
  assert abs(k['centerXmm']-p.location.x)<.01 and abs(k['centerZmm']+p.location.y-2)<.01
  cams['origins'].append([float(p.location.x),2-float(p.location.y),0])
  m=next(x for x in p.children if x.name.startswith('Skirt'))
  b=np.array([p.matrix_world.inverted()@m.matrix_world@Vector(v) for v in m.bound_box])
  cams['bounds'].append([b.min(0).tolist(),b.max(0).tolist()])
 visible=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.visible_camera]
 mats={o.name:np.array(o.matrix_world) for o in visible}
 pose(6)
 downs={o.name:np.array(o.matrix_world) for o in visible}
 pose(0)
 dg=bpy.context.evaluated_depsgraph_get()
 with (folder/'geom.tmp').open('wb') as out:
  out.write(struct.pack('<3i',W,H,len(visible)))
  for o in visible:
   mesh=o.evaluated_get(dg).data
   mesh.calc_loop_triangles()
   n=len(mesh.vertices)
   vs=np.empty(n*3,dtype='f')
   mesh.vertices.foreach_get('co',vs)
   vs=np.column_stack([vs.reshape(n,3),np.ones(n)])
   faces=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
   mesh.loop_triangles.foreach_get('vertices',faces)
   index=motion.get(o.name,0)
   out.write(struct.pack('<4i',index,kind(o),n,len(faces)//3))
   np.column_stack([proj(mats[o.name],vs),proj(downs[o.name],vs)]).astype('<f4').tofile(out)
   faces.tofile(out)
 (folder/'camera.json').write_text(json.dumps(cams),encoding='utf8')
 (folder/'geom.tmp').replace(folder/'geom.bin')
 print('GEOMETRY',view,flush=True)
def aperture():
 # Black out unneeded primary rays. No change to shadows, bounce or refraction.
 m=bpy.data.meshes.new('Isolation mask')
 m.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)])
 o=bpy.data.objects.new('Isolation mask',m)
 s.collection.objects.link(o)
 o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_volume_scatter=False
 mat=bpy.data.materials.new('Coverage');mat.use_nodes=True
 g=mat.node_tree
 coord=g.nodes.new('ShaderNodeTexCoord')
 img=g.nodes.new('ShaderNodeTexImage');img.interpolation='Closest'
 g.links.new(coord.outputs['Window'],img.inputs['Vector'])
 trans=g.nodes.new('ShaderNodeBsdfTransparent')
 empty=g.nodes.new('ShaderNodeEmission');empty.inputs[1].default_value=0
 mix=g.nodes.new('ShaderNodeMixShader')
 for i,node in enumerate([img,empty,trans]):g.links.new(node.outputs[0],mix.inputs[i])
 g.links.new(mix.outputs[0],g.nodes.get('Material Output').inputs['Surface'])
 m.materials.append(mat)
 def update(folder,name):
  prev=img.image
  img.image=bpy.data.images.load(str(folder/(name+'-mask.png')),check_existing=False)
  img.image.colorspace_settings.name='Non-Color'
  if prev:bpy.data.images.remove(prev)
  o.parent=s.camera
  o.location=(0,0,-.12)
 return update
def capture(folder,name,depth,include,samples):
 path=folder/(name+'.png')
 if path.exists():return
 if isolated:limit(folder,name)
 for n,k in motion.items():objects[n].visible_camera=include is None or k in include
 pose(depth)
 t=time.monotonic()
 s.cycles.samples=samples
 s.render.filepath=str(folder/(name+'.temp.png'))
 bpy.ops.render.render(write_still=True)
 Path(s.render.filepath).replace(path)
 print('FRAME',folder.name,name,round(time.monotonic()-t,2),flush=True)
left_receipt={}
def fit_left(cam):
 from math import sin, cos, radians, degrees, asin, atan2
 from mathutils import Matrix
 from itertools import product
 spec=json.loads((Path(__file__).resolve().parents[5]/'src/three/left-view.json').read_text(encoding='utf8'))
 # Match Kick75 in desk coordinates. Blender X right, -Y towards user, Z up.
 points=[o.matrix_world@Vector(v) for o in s.objects if o.type=='MESH' and not o.hide_render and o.visible_camera and o!=ground and o.name!='Isolation mask' for v in o.bound_box]
 lo=Vector(tuple(min(p[i] for p in points) for i in range(3)))
 hi=Vector(tuple(max(p[i] for p in points) for i in range(3)))
 center=(lo+hi)*.5
 radius=max(.100,(hi-lo).length*2.1)
 a,e,r=[radians(spec[k]) for k in ('azimuth','elevation','roll')]
 d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 right=Vector((cos(a),sin(a),0))
 rot=Matrix((right,d.cross(right),d)).transposed() @ Matrix.Rotation(r,3,'Z')
 cam.matrix_world=Matrix.Translation(center+radius*d) @ rot.to_4x4()
 cam.data.type='PERSP'
 cam.data.sensor_fit='HORIZONTAL'
 aspect=W/720
 half=0
 for xyz in product(*zip(lo,hi)):
  q=Vector(xyz)-center
  half=max(half,max(abs(q.dot(rot.col[0]))/aspect,abs(q.dot(rot.col[1])))*radius/(radius-q.dot(d)))
 cam.data.lens=cam.data.sensor_width*radius/(2*half*1.035*aspect)
 bpy.context.view_layer.update()
 world=cam.matrix_world.to_3x3()
 n=world.col[2]; R=world.col[0]
 v=Vector((0,0,1)).cross(n).normalized(); up=n.cross(v)
 measured=dict(azimuth=degrees(atan2(n.x,-n.y)),elevation=degrees(asin(n.z)),roll=degrees(atan2(R.dot(up),R.dot(v))))
 assert all(abs(measured[k]-spec[k])<.001 for k in measured)
 return dict(leftView=spec,measured=measured,world=[list(row) for row in cam.matrix_world],rangeM=radius,boundsM=[list(lo),list(hi)],lensMm=cam.data.lens)
def set_view(view):
 for n in motion:objects[n].visible_camera=True
 pose(0)
 s.camera=objects['Studio · '+view]
 if view=='left':left_receipt.update(fit_left(s.camera))
 ground.hide_render=view=='rear'
 bpy.context.view_layer.update()
 folder=root/view
 folder.mkdir(exist_ok=True,parents=True)
 if (folder/'camera.json').exists():
  assert json.loads((folder/'camera.json').read_text())['source']==fingerprint, 'New D scene requires a fresh cache'
  if view=='left':assert json.loads((folder/'camera.json').read_text()).get('leftView')==left_receipt['leftView'], 'New left view requires a fresh cache'
 return folder
isolated='--hidden' in args
views=[v for v in args[1:] if not v.startswith('--')] or ['typing','top','front','left','rear']
if not isolated:
 for view in views:
  folder=set_view(view)
  if not (folder/'geom.bin').exists():geometry(s.camera,folder,view)
 for view in views:
  folder=set_view(view)
  capture(folder,'full0',0,None,64)
  capture(folder,'plate',0,set(),32)
  for f in (6,1,2,3,4,5):capture(folder,'full'+str(f),f,None,30)
else:
 limit=aperture()
 for view in views:
  folder=set_view(view)
  for job in json.loads((folder/'groups.json').read_text()):
   capture(folder,job['name'],job['pose'],set(job['members']),8)
print('DONE',views,flush=True)
