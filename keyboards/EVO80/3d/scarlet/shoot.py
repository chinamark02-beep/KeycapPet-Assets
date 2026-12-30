"""Cycles, Blender 4.5+. Run with -- <EVO80-dir> <destination> Owner|Ancore poses width samples [save]."""
import bpy,sys,json,math
from mathutils import Matrix,Vector
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from assemble import assemble

src,dst,style,poses,width,samples,*flags=sys.argv[sys.argv.index('--')+1:]
assert style in ('Ancore','Owner')
base=Path(src).resolve()
out=Path(dst).resolve()
out.mkdir(parents=True,exist_ok=True)
kit=HERE.parents[3]/'keycaps/Ancore-Light/3d/model/ancore-light.glb'
# Optional comparison against an earlier kit. Use exactly the same case,
# switch poses, exposure and lights, importing its original unmodified PBR.
control=next((Path(f[8:]).resolve() for f in flags if f.startswith('control=')),None)
if control:
    assert style=='Ancore' and 'save' not in flags and control.is_file()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
lo,hi,pts,keys=assemble(base,(control or kit) if style=='Ancore' else None)
center=(lo+hi)*.5
meta=json.loads((base/'camera.json').read_text(encoding='utf8'))
pressed=next((f[6:].split(',') for f in flags if f.startswith('press=')),[])
if pressed:
    assert 'save' not in flags and not control and 'sweep' not in flags
    distance=meta['typing']['travel']
    for code in set(pressed):
        key=keys[code]
        key.matrix_basis=key.matrix_basis @ Matrix.Translation((0,0,-distance))
    bpy.context.view_layer.update()
R=Matrix.Rotation(math.pi/2,4,'X')
def aim(obj,pt):
    obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()

def camera(name,m):
    c=bpy.data.cameras.new(name)
    obj=bpy.data.objects.new(name,c)
    scene.collection.objects.link(obj)
    c.clip_start=.1
    c.clip_end=5500
    c.sensor_fit='HORIZONTAL'
    c.sensor_width=36
    if m['ortho']:
        c.type='ORTHO'
        c.ortho_scale=m['ortho']
    else:
        c.lens=36/(2*math.tan(math.radians(m['fov']/2))*1680/720)
    a=m['matrix']
    obj.matrix_world=R@Matrix([a[i:i+4] for i in range(0,16,4)]).transposed()
    return obj

palette=json.loads((kit.parents[2]/'kit.json').read_text(encoding='utf8'))['palette']

def separate_ink(nt,bs,paint):
    # Pure base-pigment texels retain the glTF micro-roughness maps. A
    # difference in linear RGB picks out transfer ink, including white print.
    base=bs.inputs['Base Color']
    if not base.is_linked:return
    def linear(hexpair):
        x=int(hexpair,16)/255
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    delta=nt.nodes.new('ShaderNodeVectorMath')
    delta.operation='DISTANCE'
    delta.label='Ink vs pigment'
    delta.location=(-1040,804)
    nt.links.new(base.links[0].from_socket,delta.inputs[0])
    delta.inputs[1].default_value=[linear(paint[i:i+2]) for i in (1,3,5)]
    amount=nt.nodes.new('ShaderNodeMapRange')
    amount.location=(-830,804)
    nt.links.new(delta.outputs['Value'],amount.inputs[0])
    amount.inputs['From Min'].default_value=.042
    amount.inputs['From Max'].default_value=.206
    for i,(name,target) in enumerate([('Metallic',.1),('Roughness',.43),('Coat Weight',.095),('Specular IOR Level',.17)]):
        sock=bs.inputs[name]
        mix=nt.nodes.new('ShaderNodeMix')
        mix.data_type='FLOAT'
        mix.label='Print • '+name
        mix.location=(-533+i*31,1030-195*i)
        nt.links.new(amount.outputs[0],mix.inputs[0])
        if sock.is_linked:
            nt.links.new(sock.links[0].from_socket,mix.inputs[2])
        else:mix.inputs[2].default_value=sock.default_value
        mix.inputs[3].default_value=target
        nt.links.new(mix.outputs[0],sock)
    return amount.outputs[0]

# Pigment of each lacquer tile in the Owner atlas. Its UVs differ from
# the standalone kit, in particular the green-grey ScrollLock.
def owner_pigment(code):
    if code.startswith('Digit') or code in ('F1','F2','F9','F10','F11','F12','Minus','Equal'):
        return palette['shell']
    if code in ('F3','ShiftLeft','ShiftRight'):return palette['slate']
    if code in ('F4','PrintScreen','Pause','Backquote','Backspace','CapsLock','MetaLeft','MetaRight'):
        return palette['olive']
    if code=='ScrollLock':return '#9faaa9'
    return palette['wine']

def finish(mat):
    nt=mat.node_tree
    if not nt:return
    bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs:return
    kind=mat.name.lower()
    if control and 'metallic-lacquer/' in kind:return
    plated='gold plated' in kind
    painted='metallic paint' in kind or 'metallic-lacquer' in kind
    matte='matte pbt' in kind
    scarlet=kind.startswith('scarlet |') and 'gasket' not in kind
    sprayed=kind.startswith('copper |')
    if not (matte or painted or plated or scarlet or sprayed or kind.startswith('champagne |')):return
    if scarlet:
        # Blasted red anodising. Preserve the lighter lip and deeper pockets.
        pigment=bs.inputs['Base Color']
        r,g,b,a=pigment.default_value
        pigment.default_value=(.74*r,1.84*g,.84*b,a)
    if kind.startswith('champagne |') and 'recess' not in kind:
        bs.inputs['Roughness'].default_value*=.79
        bs.inputs['Anisotropic'].default_value=.34
    if matte:
        bs.inputs['Specular IOR Level'].default_value=.27
        bs.inputs['Roughness'].default_value=.55
    if plated:
        bs.inputs['Roughness'].default_value=.216
    if painted:
        bs.inputs['Specular IOR Level'].default_value=.36
        bs.inputs['Coat IOR'].default_value=1.46
        bs.inputs['Coat Roughness'].default_value=.145
        rough=bs.inputs['Roughness']
        if rough.is_linked:
            scale=nt.nodes.new('ShaderNodeMath')
            scale.operation='MULTIPLY_ADD'
            scale.label='Satin polish'
            scale.location=(-770,345)
            # Restrain the scatter in the imported flake map. The
            # clear coat and the pigmented layer have separate lobes.
            scale.inputs[1].default_value=.47
            scale.inputs[2].default_value=.138
            nt.links.new(rough.links[0].from_socket,scale.inputs[0])
            nt.links.new(scale.outputs[0],rough)
        else:
            rough.default_value*=.86
        paint=palette[kind.split('/')[1]] if 'metallic-lacquer/' in kind else owner_pigment(mat.name.split(' / ')[1])
        ink=separate_ink(nt,bs,paint)
        if ink is not None and paint in (palette['olive'],palette['slate'],'#9faaa9'):
            # White screen print stays bright on the darker grey/blue base.
            base=bs.inputs['Base Color']
            value=nt.nodes.new('ShaderNodeMapRange')
            value.location=(-830,1240)
            value.inputs['To Min'].default_value=.64 if paint!=palette['slate'] else .84
            value.inputs['To Max'].default_value=1.12
            nt.links.new(ink,value.inputs[0])
            dye=nt.nodes.new('ShaderNodeVectorMath')
            dye.location=(-565,1240)
            dye.operation='SCALE'
            nt.links.new(base.links[0].from_socket,dye.inputs[0])
            nt.links.new(value.outputs[0],dye.inputs['Scale'])
            nt.links.new(dye.outputs[0],base)
    for k in ['Normal','Coat Normal']:
        for link in list(bs.inputs[k].links):nt.links.remove(link)
    # Texture coordinates are local millimetres, not screen space. Use one
    # scale across all widths and all views. Lacquer topcoat stays smooth.
    tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-990,-980)
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-756,-980)
    noise.inputs['Scale'].default_value=4.2 if matte else 6.5 if painted else 7.5
    noise.inputs['Detail'].default_value=1.5
    nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump');bump.location=(-376,-780)
    bump.inputs['Strength'].default_value=.29 if matte else .108 if painted else .17
    bump.inputs['Distance'].default_value=.046 if matte else .006 if plated else .025 if painted else .054
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    if scarlet or sprayed or painted or matte:
        # Small variation in the blasted surface's return, in physical space.
        pigment=bs.inputs['Base Color']
        if not pigment.is_linked or painted or matte:
            grain=nt.nodes.new('ShaderNodeMapRange')
            grain.location=(-480,-1170)
            grain.inputs['To Min'].default_value=.60 if matte else .68 if painted else .60
            grain.inputs['To Max'].default_value=1.40 if matte else 1.32 if painted else 1.40
            nt.links.new(noise.outputs['Fac'],grain.inputs[0])
            mix=nt.nodes.new('ShaderNodeVectorMath')
            mix.operation='SCALE'
            mix.location=(-190,-990)
            if pigment.is_linked:
                nt.links.new(pigment.links[0].from_socket,mix.inputs[0])
            else:mix.inputs[0].default_value=pigment.default_value[:3]
            nt.links.new(grain.outputs[0],mix.inputs['Scale'])
            nt.links.new(mix.outputs[0],pigment)
for mat in list(bpy.data.materials):
    if mat.users:finish(mat)
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=int(samples)
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.024
scene.cycles.max_bounces=6
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=4
scene.cycles.sample_clamp_indirect=5
scene.render.resolution_x=int(width)
scene.render.resolution_y=round(int(width)*720/1680)
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.use_persistent_data=True
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.16
scene.world=bpy.data.worlds.new('Neutral studio')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.79,.826,.915,1)
bg.inputs[1].default_value=.114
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

# One soft shadow source. A broad, feathered reflection crosses the dished
# tops and a much dimmer return outlines the front skirt. No image-space pass.
light('Silk • key',(-148,76,225),(-13,0,0),(228,181),.73,(1,.946,.906),-24).visible_glossy=False
light('Cool edge',(130,153,95),(35,0,4),(270,60),.102,(.91,.95,1),-16)
light('Front fill',(110,-222,115),(42,-28,7),(298,168),.092,(1,.976,.97),-9)
light('Side strip',(-253,-45,72),(-125,10,0),(43,234),.044,(.89,.942,1),3)
under=light('Weight silk',(-60,-12,-181),(32,5,-9),(272,153),.461,(1,.966,.936),35)
upper=[
    floor,
    strip('Return • palm',(-6,-214,.012),(545,285),.72,flat=True),
    strip('Return • left',(-228,8,.018),(207,86),1.28,90,True),
    strip('Shoulder strip',(-41,-224,80),(575,44),5.4),
    strip('Grazing rim west',(-286,35,55),(301,24),7.5),
    strip('Grazing rim east',(278,12,57),(228,28),6.5),
    strip('Window highlight',(-10,85,193),(588,445),5.5,-4,True,
          [(0,.02),(.17,.07),(.255,.1),(.29,.63),(.326,.13),(.438,.1),
           (.475,1.56),(.507,.19),(.565,.08),(.63,.11),(.69,.52),(.75,.1),(.89,.09),(1,.025)]),
]
lower=[under,
       strip('Return • underside',(0,34,-139),(514,192),1.8,-17,True,
             [(0,.44),(.42,.95),(.73,.44),(1,.25)]),
       strip('Rear rim',(-108,242,-45),(376,55),2.95,3)]
cams={name:camera(name,m) for name,m in meta.items() if name!='sweep'}
if 'sweep' in flags:
    assert 'save' not in flags
    scene.objects['Window highlight'].location.x+=135
for name,pt,offset,lens,roll in [
    ('bottom',(0,0,11),(-41,186,-663),56,0),
    ('detail',(128,11,29),(68,-146,196),45,10),
    ('escape',(-123,33,31),(-49,-72,170),46,-9),
    ('hero',(0,0,19),(176,-382,510),53,-16),
]:
    c=camera(name,meta['typing'])
    c.location=Vector(pt)+Vector(offset)
    aim(c,pt)
    c.rotation_euler.rotate_axis('Z',math.radians(roll))
    c.data.lens=lens
    cams[name]=c
bpy.context.view_layer.update()
for name in ('bottom','hero'):
    c=cams[name]
    inv=c.matrix_world.inverted()
    local=[inv@p for p in pts]
    bound=max(max(abs(p.x),abs(p.y)*1680/720)/-p.z for p in local)
    c.data.lens=.93*18/bound
frames={name:i+1 for i,name in enumerate(cams)}
scene.frame_start=1
scene.frame_end=len(cams)
for name,frame in frames.items():
    marker=scene.timeline_markers.new(name,frame=frame)
    marker.camera=cams[name]
    bottom=name in ('bottom','rear')
    for o in upper+lower:
        o.hide_render=bottom if o in upper else not bottom
        o.keyframe_insert(data_path='hide_render',frame=frame)
    scene.render.film_transparent=bottom
    scene.render.keyframe_insert(data_path='film_transparent',frame=frame)
def select(name):
    scene.frame_set(frames[name])
    scene.camera=cams[name]
    label='OldPaint' if control else 'Sweep' if 'sweep' in flags else 'Pressed'+style if pressed else style
    scene.render.filepath=str(out/(label+'-'+name+'.png'))
    bpy.context.view_layer.update()
    assert floor.hide_render==(name in ('bottom','rear'))
select('left')
if 'save' in flags:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=None
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.clip_end=6200
            view.overlay.show_overlays=False
            view.region_3d.view_perspective='CAMERA'
            view.region_3d.view_distance=320
            view.shading.color_type='TEXTURE'
    # A portable file must not point back to the original workstation.
    scene.render.filepath='//renders/'+style+'-'
    bpy.ops.file.pack_all()
    for image in bpy.data.images:
        if image.packed_file:image.filepath_raw='//textures/'+bpy.path.clean_name(image.name)+'.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(style+'.blend')),compress=True)
for pose in poses.split(','):
    if pose=='skip':continue
    select(pose)
    bpy.ops.render.render(write_still=True)
    print('Render',style,pose,flush=True)
