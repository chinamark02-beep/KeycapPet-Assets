from layout import *
import bpy
control=None
kit=KIT/'3d/model/ancore-light.glb'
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
    amount.inputs['From Min'].default_value=.009
    amount.inputs['From Max'].default_value=.185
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
    if matte:
        bs.inputs['Specular IOR Level'].default_value=.27
        bs.inputs['Roughness'].default_value=.615
    if plated:
        bs.inputs['Roughness'].default_value=.216
    if painted:
        bs.inputs['Specular IOR Level'].default_value=.36
        bs.inputs['Coat IOR'].default_value=1.46
        if 'metallic-lacquer/' in kind:
            separate_ink(nt,bs,palette[kind.split('/')[1]])
    for k in ['Normal','Coat Normal']:
        for link in list(bs.inputs[k].links):nt.links.remove(link)
    # Texture coordinates are local millimetres, not screen space. Use one
    # scale across all widths and all views. Lacquer topcoat stays smooth.
    tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-990,-980)
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-756,-980)
    noise.inputs['Scale'].default_value=6.6 if matte else 11.6 if painted else 7.5
    noise.inputs['Detail'].default_value=1.5
    nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump');bump.location=(-376,-780)
    bump.inputs['Strength'].default_value=.22 if matte else .094 if painted else .17
    bump.inputs['Distance'].default_value=.04 if matte else .006 if plated else .021 if painted else .054
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    if scarlet or sprayed or painted:
        # Small variation in the blasted surface's return, in physical space.
        pigment=bs.inputs['Base Color']
        if not pigment.is_linked or painted:
            grain=nt.nodes.new('ShaderNodeMapRange')
            grain.location=(-480,-1170)
            grain.inputs['To Min'].default_value=.74 if painted else .54
            grain.inputs['To Max'].default_value=1.26 if painted else 1.38
            nt.links.new(noise.outputs['Fac'],grain.inputs[0])
            mix=nt.nodes.new('ShaderNodeVectorMath')
            mix.operation='SCALE'
            mix.location=(-190,-990)
            if pigment.is_linked:
                nt.links.new(pigment.links[0].from_socket,mix.inputs[0])
            else:mix.inputs[0].default_value=pigment.default_value[:3]
            nt.links.new(grain.outputs[0],mix.inputs['Scale'])
            nt.links.new(mix.outputs[0],pigment)
