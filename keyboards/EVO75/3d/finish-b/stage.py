"""Real 3D softboxes and black flags in the EVO studio. All parameters are in scene units.
No render/photo sampling in the shader. Registered and left cameras use separate reflector positions."""
from mathutils import Vector
def cardlight(o,brightness,profile):
 nt=o.data.materials[0].node_tree
 ramp=next(n for n in nt.nodes if n.type=='VALTORGB').color_ramp
 for elm,level in zip(ramp.elements,profile): elm.color=(level,level,level,1.)
 em=next(n for n in nt.nodes if n.type=='EMISSION')
 em.inputs['Strength'].default_value=brightness
 return em
def hidecard(o):
 o.hide_set(True)
 o.visible_diffuse=False
 o.visible_glossy=True
 o.visible_shadow=False
 return o
def panel(name,xyz,wd,ht,brightness,profile):
 o=front_bounce(brightness)
 o.name=name
 o.location=Vector(xyz)*.001
 o.scale=(wd*.0005,ht*.0005,1.)
 o.rotation_euler=(Vector((0,-.01,0))-o.location).to_track_quat('Z','Y').to_euler()
 cardlight(o,brightness,profile)
 return hidecard(o)
both=[.05,.48,.84,1,.89,.65,.055]
falloff=[.85,1,.92,.56,.24,.096,.01]
frontcurve=[.63,1,.90,.585,.315,.23,.83]
for lampname in ('Rear strip','Star glint'):
 sc.objects[lampname].visible_glossy=False
tone=id.split('-')[1]
hero,palm,front,standard=optics
def byfinish(*levels):return levels[('ice','sage','light','gold','basalt','tyrian').index(tone)]
falloff=([.89,.96,.848,.512,.28,.236,.209] if tone=='ice' else [.90,1,.774,.565,.449,.415,.407] if tone not in ('sage','basalt') else [.91,1,.824,.571,.395,.337,.34])
hero*=byfinish(1.16,1.095,1.09,1.085,1.,1.10)
front*=byfinish(.99,1.181,1.21,1.115,1.15,.89)
standard*=byfinish(1.08,1.07,1.03,1.02,.92,.79)
frontcurve=[1.45,1.12,.77,.448,.33,.335,1.09]
palm*=byfinish(1.22,1.20,1.24,1.24,1.12,2.0)
near=byfinish(11.85,10.3,13.35,15.08,13.20,8.76)
cardlight(card,front,falloff)
card.scale=(.215,.145,1.)
card.location=(.004,-.202,zmin+.00002)
R=front_bounce(standard)
R.name='Studio | grey card for registered lens'
R.scale=(.208,.16,1.)
R.location=(-.007,-.215,zmin+.000025)
cardlight(R,standard,frontcurve)
hidecard(R)
T=front_bounce(.55*standard)
T.name='Studio | frontal gradient'
T.scale=(.265,.148,1.)
T.location=(0,-.207,zmin+.000024)
cardlight(T,.55*standard,[.04,.87,1,.77,.40,.21,.18])
hidecard(T)
# Diffuse sources in the original studio are unchanged, preserving cap pigments.
lipshine=panel('Chamfer reflection',(0,-280,91),620,60,104,both)
inner=panel('Near frame',(50,-24,175),626,98,byfinish(5.55,4.45,5.43,4.62,3.45,3.32),[.11,.62,.99,.8,.605,.58,.185])
far=panel('Key row reflection',(-34,137,208),565,68,hero,[.035,.235,.565,1,1.09,.863,.025])
extra=panel('Tall silk | hero',(119,106,291),571,256,palm,[.082,.71,1,.80,.50,.22,.032])
edgeglow=panel('Cool return',(224,-30,112),71,205,1.31,both)
flag=panel('Negative fill | right',(242,4,53),165,183,.15,[.08,.72,1,.69,.41,.27,.03])
def sidebounce(name,x,flux,levels):
 o=front_bounce(flux);o.name=name
 o.scale=(.084,.031,1)
 o.location=(x,.011,zmin+.000096)
 o.rotation_euler[2]=math.pi*.5
 cardlight(o,flux,levels)
 return hidecard(o)
west=sidebounce('West bounce',-.191,byfinish(2.2,1.96,2.40,2.22,2.0,1.65),[.55,.695,.759,.825,.903,.94,.963])
east=sidebounce('East bounce',.191,byfinish(3.14,2.88,2.89,2.92,3.24,2.33),[.029,.133,.185,.326,.565,.835,1.212])
band=panel('Silk | long palm reflection',(83,-9,148),496,115,near,[1.33,.875,.425,.91,.956,.415,.08] if tone!='tyrian' else [1.24,.65,.48,.60,.67,1.04,1.54])
band.rotation_euler=(0,0,0)
extra.rotation_euler=(0,0,0)
extra.location=(.09,.157,.211)
extra.scale=(.232,.076,1.)
cardlight(extra,palm,[.76,.91,1.08,.755,.108,.128,2.36])
cards=[band,west,east,R,T,inner,far,extra,edgeglow,flag,lipshine]
def lights_for(name):
 front_set=name in ('left','novelty','escape','print')
 lower=name in ('bottom','rear')
 registered=name in ('match','detail','front')
 west.hide_render=lower;east.hide_render=lower;band.hide_render=not front_set
 card.hide_render=not front_set
 R.hide_render=not registered
 T.hide_render=lower or front_set or registered
 inner.hide_render=lower or front_set
 far.hide_render=lower or front_set
 extra.hide_render=not front_set
 edgeglow.hide_render=lower
 flag.hide_render=not registered
 lipshine.hide_render=lower
