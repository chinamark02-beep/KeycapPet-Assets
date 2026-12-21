"""EVO80 in mm. Install the kit on the actual switch frames, retaining the press axis."""
from pathlib import Path
import bpy, json
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent

def import_model(path):
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False,import_shading='NORMALS')
    bpy.context.view_layer.update()
    return set(bpy.context.scene.objects)-before

def assemble(base,kit):
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1.
    import_model(base/'EVO80.glb')
    keys={o['code']:o for o in scene.objects if o.name.startswith('Key.')}
    assert len(keys)==88
    if kit:
        mapping=json.loads((HERE/'ancore-light.json').read_text(encoding='utf8'))
        assert set(mapping)==set(keys) and len(set(mapping.values()))==88
        parts=import_model(kit)
        caps={o.get('id'):o for o in parts if o.type=='MESH'}
        assert len(caps)==174
        for code,ident in mapping.items():
            parent=keys[code]
            new=caps[ident]
            assert abs(parent['widthU']-new['w'])<.002,(code,ident)
            assert parent['cherryRow']==new['cad']['cadRow'],(code,ident)
            for child in list(parent.children_recursive)[::-1]:
                bpy.data.objects.remove(child,do_unlink=True)
            parts.remove(new)
            new.parent=parent
            new.matrix_parent_inverse=Matrix.Identity(4)
            new.matrix_basis=Matrix.Identity(4)
            if new.data.users>1:
                new.data=new.data.copy()
            new.data.transform(Matrix.Scale(1000.,4))
            new.name='Ancore • '+ident
            parent['kitId']=ident
            parent['finish']='metallic paint'
            if code=='Escape':
                parent['capType']='cylindrical'
            for k in ['sourceModel','provenance']:
                parent[k]=new['cad'][k]
        for o in parts:
            bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    scene.unit_settings.scale_length=.001
    meshes=[o for o in scene.objects if o.type=='MESH']
    pts=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    low=Vector([min(p[a] for p in pts) for a in range(3)])
    high=Vector([max(p[a] for p in pts) for a in range(3)])
    print('Assembly',len(keys),low,high,flush=True)
    assert abs(high.x-low.x-357)<.2 and 39<high.z-low.z<44
    return low,high,pts,keys
