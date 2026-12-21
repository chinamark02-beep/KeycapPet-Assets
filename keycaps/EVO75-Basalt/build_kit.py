"""Re-use the matching Evo75 ANSI moulds and vector outlines, replace the printing colours."""
import json,re,shutil
from pathlib import Path

root=Path(__file__).resolve().parent
source=root.parent/'EVO75-Tyrian'
kit=json.loads((source/'kit.json').read_text(encoding='utf8'))
kit.update(id='evo75-basalt', name='EVO75 阳极灰原配',
    palette={'coal':'#242527','ash':'#3B3B3D','signal':'#CB352F'},
    artworkCredit='Evoworks / Ticktype Evo75 Basalt Grey. Matching ANSI legends traced from the Tyrian top view with ink, key colours and grouping from the Qwertykeys Basalt Grey render.')
(root/'2d/art').mkdir(exist_ok=True,parents=True)
(root/'3d/model').mkdir(exist_ok=True,parents=True)
for cap in kit['keys']:
    code=cap['id']
    light=(cap['color'] in ('iris','lilac') or code in ('Backslash','Enter')) and code not in {'F5','F6','F7','F8'}
    cap['color']='signal' if code=='Escape' else 'ash' if light else 'coal'
    if 'art' in cap:
        svg=(source/'2d'/cap['art']).read_text('utf8')
        white,count=re.subn(r'fill="#[A-Fa-f0-9]{6}"','fill="#F5F5F3"',svg)
        assert count==1
        (root/'2d'/cap['art']).write_text(white,'utf8')
(root/'kit.json').write_text(json.dumps(kit,indent=2,ensure_ascii=False)+'\n','utf8')
for p in ('3d/finish.json','presentation.json'):shutil.copyfile(source/p,root/p)
