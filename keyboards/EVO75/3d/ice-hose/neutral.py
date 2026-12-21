"""Keep the shared lenses, stage, output transform and all keycap materials."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
series=here.parents[4]/'src/three/series/studio.py'
v=series.read_text('utf8')
def once(old,new):
 global v
 assert v.count(old)==1,old
 v=v.replace(old,new)
if 'cal' in sys.argv:
 once("value(bs,'Metallic',.69);value(bs,'Coat Weight',.076);value(bs,'Coat Roughness',.36)","value(bs,'Specular IOR Level',.22);value(bs,'Specular Tint',(.90,.823,.946,1));value(bs,'Coat Weight',.019);value(bs,'Coat Roughness',.31)")
 once("grain(m,bs,6500,.000043,.57)","grain(m,bs,7450,.000032,.49)")
 once("variation(m,bs,7900,.603,1.29)","variation(m,bs,8100,.79,1.18)")
if 'tryon' in sys.argv:
 once("elif n.startswith('satin-polymer'):", "elif n.startswith(('satin-polymer','pbt-dye-sub/')):")
once('# Fixed nominal envelope,',(here.parent/'tyrian05/strips.py').read_text('utf-8-sig')+'\n# Fixed nominal envelope,')
once('def select(name):', "configDir="+repr(str(here))+"\n"+(here.parent/'tyrian05/registered.py').read_text('utf-8-sig')+"\ndef select(name):")
if "EVO75-tyrian" not in sys.argv:
 once('(.90,.823,.946,1)','(.96,.965,.97,1)')
once('def select(name):',"add('novelty',-14,58,4,(-80,45,8),190,126)\ndef select(name):")
if "EVO75-tyrian" not in sys.argv:
 once('default_value=9.35','default_value=12.8')
 # Graded silk cards only change reflected light. Keep diffuse/PBT illumination fixed.
 once("grain(m,bs,7450,.000032,.49)","grain(m,bs,9380,.000024,.46);value(bs,'Coat Weight',.046);value(bs,'Coat Roughness',.40);value(bs,'Anisotropic IOR Level',.105)")
 once("variation(m,bs,8100,.79,1.18)","variation(m,bs,9450,.74,1.265)")
 once('# Fixed nominal envelope,',"""
sc.objects['Rear strip'].visible_glossy=False
sc.objects['Star glint'].visible_glossy=False
peak={'EVO75-ice':2.15,'EVO75-sage':3.55,'EVO75-light':3.25,'EVO75-gold':3.86,'EVO75-basalt':5.55}[id]
strip('Upper silk | gradient',(-34,137,208),565,68,peak)
strip('Bezel | return',(236,-24,106),84,215,1.32)
# Fixed nominal envelope,""")
exec(compile(v,str(series),'exec'),dict(__name__='__main__',__file__=str(series)))
