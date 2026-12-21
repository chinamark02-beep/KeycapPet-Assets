from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector,Matrix
exec(open('work/hx20/run.py',encoding='utf-8-sig').read().rsplit('\nrun()',1)[0])
lighting()
sc.frame_set(11)
cam=lens('Amber desk',23,41,7,(-105,-8,10),273,178)
sc.frame_end=14;sc.timeline_markers.new('Desk',frame=14).camera=cam
sc.frame_set(14);sc.camera=cam
for o in list(sc.objects):
 if o.type=='LIGHT' and not o.name.startswith('PCB | '):o.data.energy*= .055
 if o.type=='MESH' and o.active_material and o.active_material.use_nodes:
  for n in o.active_material.node_tree.nodes:
   if n.type=='EMISSION':n.inputs['Strength'].default_value*=.059
for o in list(sc.objects):
 if o.type=='LIGHT' and o.name.startswith('PCB | '):
  o.data.animation_data.drivers[0].driver.expression='pcb*0.0121'
  o.location.z+=.0003
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.067
def area(name,pos,tar,w,h,tint,e):
 l=bpy.data.lights.new(name,'AREA')
 l.shape='RECTANGLE';l.size=w*.001;l.size_y=h*.001;l.energy=e;l.color=tint
 ob=bpy.data.objects.new(name,l);sc.collection.objects.link(ob)
 ob.location=Vector(pos)*.001
 ob.rotation_euler=(Vector(tar)*.001-ob.location).to_track_quat('-Z','Y').to_euler()
 ob.hide_set(True)
area('Lamp',(-242,56,128),(-162,10,0),120,118,(1,.56,.245),.57)
area('Evening',(-40,235,224),(-46,8,3),263,152,(.38,.765,1),2.55)
area('Rim',(-80,125,47),(-62,14,0),305,21,(.33,.81,1),.46)
area('Warm edge',(129,-55,35),(-90,0,6),25,80,(1,.43,.135),.178)
area('Front bounce',(-130,-172,56),(-99,0,4),104,116,(1,.72,.48),.196)
# In the evening reference the red light is concentrated near the lower exit.
bpy.data.materials['HX | Core'].node_tree.animation_data.drivers[0].driver.expression='board*1.47'
bpy.data.materials['HX | Mouth'].node_tree.animation_data.drivers[0].driver.expression='board*12.2'
bpy.data.materials['HX | Mouth'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.032,.001,1)
sc.update_tag()
sc.render.resolution_x=2280;sc.render.resolution_y=1512
sc.cycles.samples=int(sys.argv[-1]);sc.cycles.adaptive_threshold=.013
out=O if sc.cycles.samples>20 else X
for state,on in [('on',1.),('off',0.)]:
 sc['HX_Backlight']=on;sc.update_tag();bpy.context.view_layer.update()
 sc.render.filepath=str(out/('Desk-'+state+'.png'))
 bpy.ops.render.render(write_still=True)
if out==O:
 sc['HX_Backlight']=1.;sc.update_tag();sc.render.filepath='//Desk.png'
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'blend/Desk-05.blend'),compress=True)
