import bpy,bmesh,math,sys,json,os,time,numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
X=Path('work/hx20').resolve()
J=Path('outputs/KeycapPet/library/keycaps/GLOVE-HX20').resolve()
O=Path('outputs/HX20-EVO75').resolve()
B=Path('outputs/EVO75-Finish-B').resolve()
cat=json.loads((J/'kit.json').read_text('utf8'))
designs={i['id']:i for i in cat['keys']}
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
def child(o,name,mesh):
 ob=bpy.data.objects.new(name,mesh)
 sc.collection.objects.link(ob)
 ob.parent=o
 return ob
def blank():return [],[]
def block(arr,center,side,up,w,h,r,bottom,top,bevel=0):
 # Coordinate frame follows the slope of the front wall or the scooped crown.
 pts,faces=arr
 N=side.cross(up).normalized()
 rings=[]
 for d,inset in ([(bottom,0),(top-bevel,0),(top,bevel)] if bevel else [(bottom,0),(top,0)]):
  ring=[]
  for j,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
   for step in range(6):
    p=(j+step/5)*math.pi/2
    v=center+side*(a*(w/2-r)+(r-inset)*math.cos(p))+up*(b*(h/2-r)+(r-inset)*math.sin(p))+N*d
    ring.append(len(pts));pts.append(v)
  rings.append(ring)
 faces.append(rings[0][::-1]);faces.append(rings[-1])
 for a,b in zip(rings,rings[1:]):
  for i in range(len(a)):faces.append([a[i-1],a[i],b[i],b[i-1]])
def mesh(name,ar):
 m=bpy.data.meshes.new(name);m.from_pydata(ar[0],[],ar[1]);m.update()
 return m
def surface(o,wall,v,x=0.):
 hit,pt,n,_=o.ray_cast((x,-v,-15) if wall else (x,-16,v),(0,0,1) if wall else (0,1,0))
 assert hit,(o.name,v,x)
 return pt
def guide(o):
 z=-4.43 if o['row']<4 else -4.26
 pos=surface(o,False,z)
 y=-pos.y
 slope=(surface(o,False,z+.24)-surface(o,False,z-.24)).normalized()
 h=3.78 if y>7.6 else 3.47
 wall_y=y-2.27
 p=surface(o,True,wall_y)
 up=(surface(o,True,wall_y+.22)-surface(o,True,wall_y-.22)).normalized()
 return [(pos,slope,2.61,1.98,.34),(p,up,2.55,h,.235)]
def atlas(o):
 md=o.data;uv=md.uv_layers[0];md.uv_layers.active=uv
 uv.active_render=True;uv.name='HX20'
 wid=12.6+19.05*(o['u']-1)
 front0=-surface(o,False,-4.5).y
 for p in md.polygons:
  wall=p.center.z < -5.6 and p.normal.z < -.77
  for i in p.loop_indices:
   v=md.vertices[md.loops[i].vertex_index].co
   x,y=uv.data[i].uv
   if wall:
    uv.data[i].uv=(max(.006,min(.994,.5+.9*v.x/wid)),max(.008,min(.286,.15+(-v.y-front0*.62)*.22/3.23)))
   elif x>.02:uv.data[i].uv=(.05+(x-.03125)*.96,.3+(y-.03125)*.68/.9375)
   else:uv.data[i].uv=(.01,.99)
def cut(o,shape):
 # Boolean sockets for two recessed synthetic ruby windows and independent diffusers.
 cutters=blank();lens=blank();chip=[blank(),blank()];ref=[]
 for i,(pos,up,w,h,r) in enumerate(guide(o)):
  axis=Vector((1,0,0))
  ref.append(list(pos))
  block(cutters,pos,axis,up,w+.045,h+.055,r,-1.23,.36)
  block(lens,pos,axis,up,w,h,r,-.52,.025,.045)
  block(chip[i],pos,axis,up,w-.06,h-.06,r,-.68,-.55)
 th=child(o,'Routing pass',mesh('Die',cutters))
 src=o.data.copy()
 bm=bmesh.new();bm.from_mesh(src)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
 bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001)
 bm.to_mesh(src);bm.free()
 o.data=src
 mod=o.modifiers.new('Lamp recesses','BOOLEAN')
 mod.operation='DIFFERENCE';mod.object=th;mod.solver='EXACT'
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 dst=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True)
 o.modifiers.clear()
 bpy.data.objects.remove(th,do_unlink=True)
 o.data=dst
 dst.name='Socket / '+shape
 bpy.context.view_layer.update()
 depth=[(surface(o,False,ref[0][2])-Vector(ref[0])).length,(surface(o,True,-ref[1][1])-Vector(ref[1])).length]
 print('RECESS',shape,len(dst.vertices),depth,flush=True)
 assert min(depth)>.98 and max(depth)<4.9
 dst.materials.clear()
 return dst,mesh('Red filter '+shape,lens),mesh('Die N '+shape,chip[0]),mesh('Die S '+shape,chip[1]),ref
def prepare():
 sc.frame_set(2)
 keys=[o for o in sc.objects if o.get('role')=='key']
 assert len(keys)==80
 cache={}
 for o in keys:
  if o.data.users>1:o.data=o.data.copy()
  atlas(o)
  o.data.materials.clear()
  shape=o['profile']
  if any(designs[f[o.name]]['led'] for f in cat['layouts'].values()):
   if shape not in cache:
    src=o.data
    cache[shape]=cut(o,shape)
    o.data=src
   body,cover,top,side,ref=cache[shape]
   for n,md in [('Recessed',body),('Ruby',cover),('Core',top),('Mouth',side)]:
    ob=child(o,o.name+' | '+n,md)
    ob['component']=n
    ob.hide_render=True
   o['topWindow']=ref[0];o['frontWindow']=ref[1]
  print('KEY',o.name,o['profile'],len(o.data.vertices))
 for ob in bpy.data.objects:
  if ob.get('role')=='key':ob['kit']='GLOVE-HX20'
 bpy.ops.wm.save_as_mainfile(filepath=str(X/'template.blend'),compress=True)
if __name__=='__main__':prepare()
