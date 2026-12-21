import bpy, math
from mathutils import Vector
scene=bpy.context.scene
center=Vector((0,0,19))
lo=Vector((0,0,0))
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=4500,location=(0,0,lo.z-.012))
floor=bpy.context.object
floor.name='Studio | graphite sweep'
floor_mat=bpy.data.materials.new('Graphite paper')
floor_mat.use_nodes=True
surf=floor_mat.node_tree.nodes.get('Principled BSDF')
surf.inputs[0].default_value=(.098,.097,.12,1)
surf.inputs['Roughness'].default_value=.83
surf.inputs['Specular IOR Level'].default_value=0.
floor.data.materials.append(floor_mat)

def light(name,xyz,target,size,power,tint=(1,.98,.956),turn=0):
    l=bpy.data.lights.new(name,'AREA')
    l.shape='RECTANGLE'
    l.size,l.size_y=size
    l.energy=power*1e6
    l.color=tint
    obj=bpy.data.objects.new(name,l)
    scene.collection.objects.link(obj)
    obj.location=center+Vector(xyz)
    aim(obj,center+Vector(target))
    obj.rotation_euler.rotate_axis('Z',math.radians(turn))
    return obj

def strip(name,xyz,size,power,turn=0,flat=False,profile=None):
    # A light tent's gradient cards are reflected only. They must never
    # contribute an extra camera-space colour layer or cast a second shadow.
    bpy.ops.mesh.primitive_plane_add(size=2,location=Vector(xyz))
    o=bpy.context.object
    o.name=name
    o.scale=(size[0]*.5,size[1]*.5,1)
    if not flat:aim(o,center)
    o.rotation_euler.rotate_axis('Z',math.radians(turn))
    o.visible_camera=False
    o.visible_diffuse=False
    o.visible_shadow=False
    o.visible_transmission=False
    o.visible_volume_scatter=False
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    o.data.materials.append(m)
    nt=m.node_tree
    nt.nodes.clear()
    def node(kind,x):
        n=nt.nodes.new('ShaderNode'+kind);n.location=(x,0);return n
    tex=node('TexCoord',-920)
    split=node('SeparateXYZ',-730)
    ramp=node('ValToRGB',-510)
    r=ramp.color_ramp
    r.elements.remove(r.elements[1])
    r.interpolation='B_SPLINE'
    for i,(x,w) in enumerate(profile or [(0,.015),(.17,.34),(.33,1.15),(.57,.78),(.82,.25),(1,.045)]):
        e=r.elements.new(x) if i else r.elements[0]
        e.color=(w,w,w,1)
    em=node('Emission',-202)
    em.inputs['Strength'].default_value=power
    m.cycles.emission_sampling='NONE'
    target=node('OutputMaterial',20)
    nt.links.new(tex.outputs['UV'],split.inputs[0])
    nt.links.new(split.outputs[0],ramp.inputs[0])
    nt.links.new(ramp.outputs['Color'],em.inputs['Color'])
    nt.links.new(em.outputs[0],target.inputs[0])
    o.hide_set(True)
    return o

light('Silk • key',(-99,35,240),(-13,0,0),(258,181),.532,(1,.945,.958),-36).visible_glossy=False
light('Cool edge',(102,141,66),(35,0,4),(301,43),.162,(.895,.946,1),-16)
light('Front fill',(122,-213,112),(73,-35,7),(228,148),.133,(1,.97,.975),-9)
light('Side strip',(-240,-48,69),(-125,10,0),(30,220),.062,(.88,.932,1),3)
under=light('Weight silk',(-60,-12,-181),(32,5,-9),(272,153),.461,(1,.966,.936),35)
upper=[
    floor,
    # Negative fill across the far end of the silk keeps the white
    # transfer on Print / PgUp legible from the registered left camera.
    strip('Negative fill',(220,122,118),(143,145),.46,-2,True),
    strip('Return • palm',(-6,-214,.012),(545,285),.94,flat=True),
    strip('Return • left',(-228,8,.018),(207,86),1.68,90,True),
    strip('Key row gradient',(10,81,188),(501,261),3.8,-17,True,
          [(0,.045),(.22,.5),(.29,.045),(.44,.16),(.53,1.3),(.62,.14),(.80,.07),(1,.42)]),
    strip('Shoulder strip',(-41,-224,80),(575,24),18.,0),
    strip('Grazing rim west',(-286,35,55),(301,22),18.,0),
    strip('Grazing rim east',(278,12,57),(228,16),13.,0),
    strip('Window highlight',(-18,64,175),(481,244),4.0,7,True,
          [(0,.07),(.08,.39),(.22,.06),(.36,.71),(.43,.06),(.56,.08),(.61,1.25),(.70,.15),(.87,.02),(1,.42)]),
]
lower=[under,
       strip('Return • underside',(0,34,-139),(514,192),1.8,-17,True,
             [(0,.44),(.42,.95),(.73,.44),(1,.25)]),
       strip('Rear rim',(-108,242,-45),(376,55),2.95,3)]
