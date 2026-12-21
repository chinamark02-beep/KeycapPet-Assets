"""Build shared PBR finishes and render a selection with Blender CLI. Run at workspace root."""
from pathlib import Path
from hashlib import sha256
import json,struct,sys,runpy
here=Path(__file__).resolve().parent
data=runpy.run_path(str(here/'coatings.py'))
matrix=data['finishes']
hardware=data['hardware']
work=Path('work/evo-finish-b')
models=work/'inputs'
series=here.parents[4]/'src/three/series/studio.py'
def make_model(label,src,dst):
 key=label.split('-')[1]
 rgb,lower,m,r,*optics=matrix[key]
 raw=src.read_bytes();length=struct.unpack_from('<I',raw,12)[0]
 body=json.loads(raw[20:20+length])
 changed={}
 for mat in body['materials']:
  n=mat['name']
  if n not in ('anod','base.bottom') and n not in hardware[key]: continue
  p=mat['pbrMetallicRoughness']
  if n in ('anod','base.bottom'):
   bottom=n=='base.bottom'
   p.update(baseColorFactor=(lower if bottom else rgb)+[1],metallicFactor=m-.035 if bottom else m,roughnessFactor=r+.024 if bottom else r)
  else:
   p['baseColorFactor']=hardware[key][n]+[1]
  changed[n]=p
 assert len(changed)==2+len(hardware[key])
 head=json.dumps(body,ensure_ascii=False,separators=(',',':')).encode()
 head+=b' '*(-len(head)%4)
 glb=struct.pack('<4sIII4s',b'glTF',2,len(raw)-length+len(head),len(head),b'JSON')+head+raw[20+length:]
 dst.write_bytes(glb)
 return dict(source=sha256(raw).hexdigest(),output=sha256(glb).hexdigest(),materials=changed,optics=optics)
def render():
 out,ids,poses,width,samples=sys.argv[sys.argv.index('--')+1:]
 out=Path(out)
 for q in ['models','check']:(out/q).mkdir(parents=True,exist_ok=True)
 program=series.read_text('utf8')
 def once(original,new):
  nonlocal program
  assert program.count(original)==1,original
  program=program.replace(original,new)
 once("value(bs,'Metallic',.69);value(bs,'Coat Weight',.076);value(bs,'Coat Roughness',.36)",
      "value(bs,'Specular IOR Level',.28);value(bs,'Specular Tint',(.97,.974,.98,1));value(bs,'Coat Weight',.040);value(bs,'Coat Roughness',.375);value(bs,'Anisotropic IOR Level',.09)")
 once("grain(m,bs,6500,.000043,.57)","grain(m,bs,8650,.000027,.48)")
 once("variation(m,bs,7900,.603,1.29)","variation(m,bs,9080,.735,1.26)")
 once("elif n.startswith('satin-polymer'):", "elif n.startswith(('satin-polymer','pbt-dye-sub/')):")
 once('# Fixed nominal envelope,',(here/'stage.py').read_text('utf-8-sig')+'\n# Fixed nominal envelope,')
 once('def select(name):',"configDir="+repr(str(here))+"\n"+(here.parent/'tyrian05/registered.py').read_text('utf-8-sig')+"\nadd('novelty',-14,58,4,(-80,45,8),190,126)\ndef select(name):")
 once(" sc.render.resolution_x=width"," lights_for(name)\n sc.render.resolution_x=width")
 once('card,underside,bounce,lip,under2]:','card,underside,bounce,lip,under2]+cards:')
 once("sc.render.filepath='//'+id+'.png'","sc.render.filepath='//'+id+'.png'\n sc['finish_revision']='EVO75 / B'\n sc['fit']=id\n sc['light_card_values']=optics")
 # Per-camera exposure is fixed. Match frame keeps its wider official-reference crop on reopen.
 once("mark.camera=cams[pose]","mark.camera=cams[pose]\n  if pose=='match': mark.camera.data.passepartout_alpha=1")
 for suffix in ids.split(','):
  label='EVO75-'+suffix
  modelout=out/'models'/(label+'.glb')
  log=make_model(label,models/modelout.name,modelout)
  (out/'check'/(label+'.pbr.json')).write_text(json.dumps(log,indent=2),encoding='utf8')
  selected=poses
  if poses=='proof':
   selected='left,typing,'+('novelty' if '-' in suffix else 'match')
   if suffix in ['light-stock','gold-stock','basalt-stock','tyrian-stock']:selected='left,typing'
  sys.argv=['blender','--',str(modelout),str(out),label,width,samples,selected,'wide-proof']
  print('START',label,flush=True)
  exec(compile(program,str(series),'exec'),dict(__name__='__main__',__file__=str(series),optics=log['optics']))
if __name__=='__main__':render()
