import bpy,sys,json,hashlib
from pathlib import Path
O=Path('outputs/HX20-EVO75').resolve()
kit=json.loads((O/'layouts.json').read_text('utf8'))
result={}
for tag,m in kit['layouts'].items():
 p=O/'blend'/('HX20-'+tag+'.blend')
 if not p.exists():continue
 bpy.ops.wm.open_mainfile(filepath=str(p))
 s=bpy.context.scene
 wc=0;dct={};lit={}
 for name,k in m.items():
  ob=s.objects[name];mat=ob.active_material
  assert ob.get('HX_part')==k and ob.get('role')=='key'
  if name!='Space':
   img=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
   assert img.packed_file and img.size[0]>10
   if name in kit['fixed']:dct[name]=hashlib.sha256(img.packed_file.data).hexdigest()
  if ob['HX_window']:
   assert {c['component'] for c in ob.children if 'component' in c}=={'Mouth','Ruby','Core'}
   wc+=1
 assert sum(1 for x in s.objects if x.get('role')=='key')==80
 assert len(dct)==47 and s.objects['Backslash']['HX_window']==0
 if result:assert result['01']['alphaMasks']==dct
 for val in [0,1]:
  s['HX_Backlight']=float(val);s.update_tag();bpy.context.view_layer.update()
  powers=[b.data.energy for b in s.objects if b.name.startswith('PCB | ')]
  em=bpy.data.materials['HX | Core'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value
  assert min(powers)>0 and em>0 if val else max(powers)==0 and em==0
  lit[val]=[round(em,3),round(sum(powers),6)]
 cams={}
 for frame,name in [(1,'left'),(2,'typing'),(11,'macro'),(12,'enter')]:
  s.frame_set(frame)
  assert s.camera.name==name, s.camera.name
  cams[name]=[[round(v,7) for v in row] for row in s.camera.matrix_world]
  if result: assert result['01']['cameras'][name]==cams[name]
 print('OK',tag,wc,lit,flush=True)
 result[tag]=dict(windows=wc,keys=80,alphaMasks=dct,cameras=cams,power=lit)
(O/'check'/'blend-audit.json').write_text(json.dumps(result,indent=2),'utf8')
