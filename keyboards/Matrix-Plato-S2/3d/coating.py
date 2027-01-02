"""Blender 4.5 | Three-scale spray coating, shared millimetre frame for the WKL shell."""
from pathlib import Path
import bpy

def apply(scene, color):
 slots=['Ceramic coat','CNC return','Lower case']
 path=Path(__file__).with_name('spray.blend')
 with bpy.data.libraries.load(str(path),link=False) as (src,dst):
  dst.materials=[color+' / '+slot for slot in slots]
 anchor=bpy.data.objects.new('Coating coordinates | mm',None)
 scene.collection.objects.link(anchor)
 anchor.parent=scene.objects['00 / WKL monocoque']
 anchor.matrix_parent_inverse=anchor.parent.matrix_world.inverted()
 anchor.scale=(.001,)*3
 anchor.empty_display_size=2
 for slot,mat in zip(slots,dst.materials):
  old=bpy.data.materials[slot]
  bs=next(n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  base=bs.inputs['Base Color'].default_value
  tint=mat.node_tree.nodes['Tint in binder'].inputs[0].default_value
  assert max(abs(a-b) for a,b in zip(base,tint))<1.e-5
  for n in mat.node_tree.nodes:
   if n.type=='TEX_COORD':n.object=anchor
  old.user_remap(mat)
  bpy.data.materials.remove(old)
  mat.name=slot
 bpy.context.view_layer.update()
 assert max(abs(v-.001) for v in anchor.matrix_world.to_scale())<1e-7
