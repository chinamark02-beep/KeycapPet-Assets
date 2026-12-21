"""World-space satin powder finish for the Matrix S2. Blender 4.5, units in m.
The extra scalar pass carries only the filtered grain of the painted surfaces
through Cycles denoising. Uncoated materials write zero, i.e. unity gain.
"""
def pass_setup(sc):
 layer=sc.view_layers[0]
 layer.aovs.add().name='Powder'
 layer.aovs['Powder'].type='VALUE'
 sc.use_nodes=True
 tree=sc.node_tree
 tree.nodes.clear()
 def node(kind,x,y):
  n=tree.nodes.new('CompositorNode'+kind);n.location=(x,y)
  return n
 image=node('RLayers',-590,160)
 gain=node('Math',-300,-35);gain.operation='ADD'
 gain.inputs[1].default_value=1
 tree.links.new(image.outputs['Powder'],gain.inputs[0])
 mul=node('MixRGB',-70,150);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
 tree.links.new(image.outputs['Image'],mul.inputs[1])
 tree.links.new(gain.outputs[0],mul.inputs[2])
 tree.links.new(mul.outputs[0],node('Composite',160,150).inputs[0])

def apply(mat,bs,color):
 nt=mat.node_tree
 rim=mat.name=='CNC return'
 side=mat.name=='Lower case'
 blue=color=='sea'
 def node(kind,x,y):
  obj=nt.nodes.new('ShaderNode'+kind);obj.location=(x,y)
  return obj
 def link(src,dst):
  nt.links.new(src,dst)
 def calc(op,a,b,x,y):
  n=node('Math',x,y);n.operation=op
  for i,k in enumerate((a,b)):
   if isinstance(k,(int,float)):n.inputs[i].default_value=k
   else:link(k,n.inputs[i])
  return n.outputs[0]
 pos=node('NewGeometry',-1750,100).outputs['Position']
 def noise(scale,detail,y):
  n=node('TexNoise',-1510,y)
  n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
  n.inputs['Roughness'].default_value=.58
  link(pos,n.inputs['Vector'])
  return n.outputs['Fac']
 # A broad skin over a second finer, non-periodic structure. Use the same
 # field on the deck, opening walls and rounded return, never restart at a UV seam.
 skin=noise(1780,2.45,410)
 tooth=noise(5530,1.4,-80)
 def relief(a,distance,strength,normal,x):
  bump=node('Bump',x,-260)
  link(a,bump.inputs['Height'])
  bump.inputs['Strength'].default_value=strength
  bump.inputs['Distance'].default_value=distance
  if normal is not None:link(normal,bump.inputs['Normal'])
  return bump.outputs[0]
 base=relief(skin,.000055,.51,None,-990)
 fine=relief(tooth,.000032,.48,base,-510)
 link(fine,bs.inputs['Normal'])
 rough=node('MapRange',-280,320)
 link(skin,rough.inputs[0])
 center=bs.inputs['Roughness'].default_value
 rough.inputs[3].default_value=center-.159
 rough.inputs[4].default_value=center+.159
 link(rough.outputs[0],bs.inputs['Roughness'])
 bs.inputs['IOR'].default_value=1.485
 bs.inputs['Specular IOR Level'].default_value=.39 if blue else .35
 bs.inputs['Coat Weight'].default_value=.031
 bs.inputs['Coat Roughness'].default_value=.49
 # The film is opaque pigmented paint. Do not let the bare metal act as a mirror.
 skin0=calc('SUBTRACT',skin,.5,-1230,730)
 tooth0=calc('SUBTRACT',tooth,.5,-1230,525)
 a=calc('MULTIPLY',skin0,.47,-1000,730)
 b=calc('MULTIPLY',tooth0,1.02,-1000,520)
 field=calc('ADD',a,b,-810,685)
 strength=(.88 if blue else .65)*(.70 if rim else .87 if side else 1.)
 gain=calc('MULTIPLY',field,strength,-595,690)
 o=node('OutputAOV',-328,680)
 o.aov_name='Powder'
 link(gain,o.inputs['Value'])
