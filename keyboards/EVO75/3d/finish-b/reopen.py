"""Run the shared read-back validation and check saved studio flags on all frames."""
from pathlib import Path
base=Path(__file__).resolve().parents[5]/'src/three/series/reopen.py'
program=base.read_text('utf-8-sig')
key='        matrix=sc.camera.matrix_world'
assert program.count(key)==1
program=program.replace(key,"""        assert sc.get('fit')==id and sc.get('finish_revision')=='EVO75 / B'
        assert sc.objects['Silk | long palm reflection'].hide_render==(label not in ('left','novelty','escape','print'))
        assert sc.objects['Studio | grey card for registered lens'].hide_render==(label not in ('match','detail','front'))
        for name in ('anod','base.bottom'):
            mat=bpy.data.materials[name]
            nds=mat.node_tree.nodes
            assert any(n.type=='BUMP' for n in nds)
            bs=next(n for n in nds if n.type=='BSDF_PRINCIPLED')
            assert bs.inputs['Base Color'].is_linked and bs.inputs['Normal'].is_linked
        matrix=sc.camera.matrix_world""")
exec(compile(program,str(base),'exec'))
