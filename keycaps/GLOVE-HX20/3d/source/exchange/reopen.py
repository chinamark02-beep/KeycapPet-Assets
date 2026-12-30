"""Reimport all six portable cap assemblies into clean Blender scenes."""
import bpy, json
from pathlib import Path

lib=Path(__file__).resolve().parents[3]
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
        maps=[a.image for a in o.data.materials[0].node_tree.nodes if a.type=='TEX_IMAGE']
        need={'ABS-normal','ABS-roughness'}
        if code!='Space':
            need.add(label)
            n+=1
        assert {image.name for image in maps}==need and all(image.packed_file for image in maps)
        assert len(o.data.uv_layers)==(1 if code=='Space' else 2)
    print('REOPENED',tag,len(roots),n,len(objects),flush=True)
