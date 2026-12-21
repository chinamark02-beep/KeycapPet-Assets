# The broad overhead diffusers light the caps. Flag their direct reflection off the aluminium.
for name in ('West window','East ribbon','Return line','Axial flash','Rear strip','Star glint','Bevel return','Low rake'):
 sc.objects[name].visible_glossy=False
em=next(n for n in card.active_material.node_tree.nodes if n.type=='EMISSION')
em.inputs['Strength'].default_value=10.25


# Feathered sources for the chamfer and the top of the palm edge.
# Flags cut both ends of each strip. Visible only as reflections, like the main front card.
def strip(name,xyz,wd,ht,peak):
 o=front_bounce(peak)
 o.name=name
 o.location=Vector(xyz)*.001
 o.scale=(wd*.0005,ht*.0005,1.)
 o.rotation_euler=(Vector((0,-.07,0))-o.location).to_track_quat('Z','Y').to_euler()
 nt=o.data.materials[0].node_tree
 ramp=next(n for n in nt.nodes if n.type=='VALTORGB').color_ramp
 for p,b in zip(ramp.elements,[.02,.5,.88,1,.92,.65,.02]):p.color=(b,b,b,1)
 o.hide_set(True)
 return o

strip('Silver lip',(0,-280,91),610,38,68)
strip('Right return',(38,-34,146),566,77,7.4)

# Rake the bank from the left. Reduce bounced fill along the far wall.
for key,ratio in {'West window':.79,'East ribbon':.49,'Return line':.43,'Right fill':.67,'Axial flash':.55,'Rear strip':.59,'Low rake':.48,'Front lift':.72,'Silk':1.05}.items():
 sc.objects[key].data.energy*=ratio
sc.objects['Silk'].location.x-=.041
sc.objects['Silk'].data.size*=.82
sc.objects['Silk'].rotation_euler=(Vector((-.11,-.03,0))-sc.objects['Silk'].location).to_track_quat('-Z','Y').to_euler()
