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
once('# Fixed nominal envelope,',(here/'strips.py').read_text('utf-8-sig')+'\n# Fixed nominal envelope,')
once('def select(name):', "configDir="+repr(str(here))+"\n"+(here/'registered.py').read_text('utf-8-sig')+"\ndef select(name):")
exec(compile(v,str(series),'exec'),dict(__name__='__main__',__file__=str(series)))
