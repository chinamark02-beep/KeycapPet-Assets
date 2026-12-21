"""Reimport all six portable cap assemblies into clean Blender scenes."""
import bpy, json
from pathlib import Path

lib=Path('outputs/KeycapPet/library/keycaps/GLOVE-HX20')
catalog=json.loads((lib/'kit.json').read_text('utf8'))
for tag,layout in catalog['layouts'].items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=(lib/f'3d/model/HX20-{tag}.glb').resolve()
    assert bpy.ops.import_scene.gltf(filepath=str(path))=={'FINISHED'}
    objects=bpy.context.scene.objects
    roots={o.name:o for o in objects if o.get('role')=='key' and o.parent is None}
    assert roots.keys()==layout.keys()
    assert all(o.type=='MESH' for o in objects)
    n=0
    for code,label in layout.items():
        o=roots[code]
        assert len(o.data.materials)==1 and label==o['HX_part']
        assert .017<o.dimensions.x<.125
        if code=='Space':continue
        art=[a.image for a in o.data.materials[0].node_tree.nodes if a.type=='TEX_IMAGE']
        assert len(art)==1 and art[0].name==label and art[0].packed_file
        assert len(o.data.uv_layers)==1
        n+=1
    print('REOPENED',tag,len(roots),n,len(objects),flush=True)
