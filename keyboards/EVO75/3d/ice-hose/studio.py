"""Same lighting and exposure on both variants. Use registered product camera to check the Ice Blue coating."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
shared=here.parents[4]/'src/three/series/studio.py'
src=shared.read_text('utf8')
def once(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
once('def select(name):','configDir='+repr(str(here))+'\n'+(here.parent/'tyrian05/registered.py').read_text('utf-8-sig')+'\ndef select(name):')
if 'EVO75-tyrian' in sys.argv:
 once("value(bs,'Metallic',.69);value(bs,'Coat Weight',.076);value(bs,'Coat Roughness',.36)","value(bs,'Specular IOR Level',.22);value(bs,'Specular Tint',(.90,.823,.946,1));value(bs,'Coat Weight',.019);value(bs,'Coat Roughness',.31)")
 once("grain(m,bs,6500,.000043,.57)","grain(m,bs,7450,.000032,.49)")
 once("variation(m,bs,7900,.603,1.29)","variation(m,bs,8100,.79,1.18)")
elif 'ice' in sys.argv:
 once("value(bs,'Metallic',.69)", "value(bs,'Metallic',.715)")
if 'ice' in sys.argv:
 once('# Fixed nominal envelope,',(here/'reflectors.py').read_text('utf-8-sig')+'\n# Fixed nominal envelope,')
exec(compile(src,str(shared),'exec'),dict(__name__='__main__',__file__=str(shared)))
