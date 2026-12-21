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
if 'strips' in options:
 emission=next(n for n in card.data.materials[0].node_tree.nodes if n.type=='EMISSION')
 emission.inputs['Strength'].default_value=9.35
 strip('Outer lip | silver silk',(0,-280,91),612,54,138)
 strip('Inner return | voile',(55,-24,175),598,99,6.5)
