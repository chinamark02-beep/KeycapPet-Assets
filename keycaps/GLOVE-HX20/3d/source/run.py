import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path('work/hx20').resolve()))
from materials import *
def lens(name,az,el,roll,target,dist,span):
 a,e,t=[math.radians(s) for s in (az,el,roll)]
 v=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
 c=bpy.data.cameras.new(name)
 o=bpy.data.objects.new(name,c);sc.collection.objects.link(o)
 o.matrix_world=Matrix.Translation((Vector(target)+v*dist)*.001)@(-v).to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(t,4,'Z')
 c.clip_start=.002;c.clip_end=10;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.lens=36*dist/span
 return o
def sample(keys):
 def xy(o,v):
  p=world_to_camera_view(sc,sc.camera,o.matrix_world@Vector(v));return [round(p.x*sc.render.resolution_x,3),round((1-p.y)*sc.render.resolution_y,3)]
 q={}
 for name,o in keys.items():
  wid=12.05+19.05*(o['u']-1)
  z=-4.30 if name!='Space' else -4
  cc=[xy(o,surface(o,False,v,u)) for u,v in [(-wid*.45,7.52),(wid*.45,7.52),(wid*.45,z),(-wid*.45,z)]]
  q[name]={'corners':cc}
  if o['HX_window']:
   q[name].update(top=xy(o,o['topWindow']),wall=xy(o,o['frontWindow']))
 return q
def lighting():
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
 sc.cycles.use_denoising=True;sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=9
 sc.render.use_persistent_data=True
def shot(out,tag,keys,view,w,spp,state):
 sc.frame_set({'typing':2,'left':1,'macro':11,'enter':12,'qa':13}[view])
 sc.camera=sc.objects[view]
 sc['HX_Backlight']=float(state=='on')
 sc.update_tag()
 sc.render.resolution_x=w;sc.render.resolution_y=round(w/(2.05 if view in ['typing','left'] else 1.52)/2)*2
 sc.cycles.samples=spp;sc.cycles.adaptive_threshold=.015 if spp>=20 else .04
 bpy.context.view_layer.update()
 file=f'{tag}-{view}-{state}'
 for p in ['images','check','blend']:(out/p).mkdir(parents=True,exist_ok=True)
 (out/'check'/(file+'.json')).write_text(json.dumps(sample(keys)),'utf8')
 sc.render.filepath=str(out/'images'/(file+'.png'))
 t=time.time()
 bpy.ops.render.render(write_still=True)
 print('SHOT',file,round(time.time()-t,2),flush=True)
def save(out,tag,keys):
 sc.frame_set(1);sc.camera=sc.objects['left'];sc['HX_Backlight']=1.;sc.update_tag()
 sc.render.resolution_x=2400;sc.render.resolution_y=1170
 sc.cycles.samples=36;sc.cycles.adaptive_threshold=.012
 sc.render.filepath='//HX20-'+tag+'.png'
 bpy.context.view_layer.update()
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'blend'/('HX20-'+tag+'.blend')),compress=True)
def run():
 dest,tags,views,lights,w,spp,*opts=sys.argv[sys.argv.index('--')+1:]
 out=Path(dest).resolve()
 for i,tag in enumerate(tags.split(',')):
  global sc
  if i:
   bpy.ops.wm.open_mainfile(filepath=str(X/'template.blend'))
   import geometry,materials
   sc=geometry.sc=materials.sc=bpy.context.scene
  lighting()
  keys=install(tag)
  for k,(n,cam) in enumerate([('macro',(-19,49,11,(-95,-6,11),288,197)),('enter',(19,55,-11,(93,-7,8),282,191)),('qa',(0,61,0,(-94,-9,10),440,168))]):
   v=lens(n,*cam)
   sc.timeline_markers.new(n,frame=k+11).camera=v
  sc.frame_end=13
  for view in views.split(','):
   for state in lights.split(','):
    sz=int(w) if view in ('left','typing') else int(opts[0]) if opts else int(w)
    shot(out,tag,keys,view,sz,int(spp),state)
  if 'save' in opts:save(out,tag,keys)
  if 'glb' in opts:
   import exchange
   exchange.export(sc,out,keys,tag)
run()
