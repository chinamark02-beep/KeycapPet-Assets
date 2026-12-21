"""Assemble all of the illustrated TUTKEYS Yakeylt PBT caps and the QK100 pick list."""
from pathlib import Path
from collections import Counter
import json
from press import Kit
from base import add_base
from novelty import add_novelties, ISO_BAND
here = Path(__file__).resolve().parent
def read(file):
    return json.loads(file.read_text('utf-8-sig'))
def save(file, item):
    file.write_text(json.dumps(item,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
colors={'cream':'#e6d8c9','red':'#d52539'}
inks={'#B42B30':'#c43236','#F4E3CC':'#f1dfc9'}
kit=Kit(here,'tut-yakeylt','土酱乳酸菌 · Yakeylt',colors,'TUTKEYS / Yakeylt. Hiragana, base and novelty. Reconstructed from the supplied kitting sheet and product close-up.')
add_base(kit)
add_novelties(kit)
by_id={k['id']:k for k in kit.keys}
for k in kit.keys:
    k['finish']='PBT'
    if k['id']=='YakeyltISO':
        k['wrapRearBand']=ISO_BAND/266.19
    if k.get('art'):
        img=here/'2d'/k['art']
        markup=img.read_text('utf8')
        for before,after in inks.items():
            markup=markup.replace(before,after)
        img.write_text(markup,encoding='utf8')
kit.doc.update(material='PBT',reference=['originals/Yakeylt.png','originals/Details.png'],ink=inks)
kit.finish()
layout=read(here.parents[1]/'keyboards/QK100MK2/3d/studio/layout.json')['keys']
cream=read(here/'qk100-map.json')
reds=read(here/'red-map.json')
mounted=dict(cream)
for p in layout:
    code=p['code']
    if p['row']==1:
        mounted[code]='SealRed' if code=='Delete' else reds[code]
mounted.update(Enter='YakeyltEnter',PageUp='SmileR3',PageDown='SmileR2',PrintScreen='Bottle1',Fn='Volume100Left')
for p in layout:
    k=by_id[mounted[p['code']]]
    assert k['row']==(4,4,3,2,1,1)[p['row']] and (k['w'],k['h'])==(p['u'],p['v']), (k,p)
    assert (k['color']=='red')==(p['row']==1)
assert len(set(mounted.values()))==len(layout)==100
save(here/'qk100-yakeylt.json',mounted)
# Standalone ISO detail. This is not a conversion of the mounted ANSI board.
iso=dict(RedMinus=[0,0], RedEqual=[1,0], RedBackspace=[2,0], SealRed=[4,0],
    KeyP=[-.5,1], BracketLeft=[.5,1], BracketRight=[1.5,1], YakeyltISO=[2.5,1], SmileR3=[4,1],
    Semicolon=[-.25,2], Quote=[.75,2], PipeR2=[1.75,2], SmileR2=[4,2],
    Period=[-.75,3], Slash=[.25,3], Shift175=[1.25,3], ArrowUp=[3,3], Volume100Left=[4,3])
placed={mounted[p['code']]:[round(p['x']/19.05-p['u']/2,6),round(p['y']/19.05-p['v']/2,6)] for p in layout}
save(here/'presentation.json',dict(initial='mounted',
    finish='Cherry 高度拟合 · 哑光 PBT',scopeLabels=dict(mounted='QK100 Mk2 · 红色个性排',novel='红色增补与乳酸菌图案'),
    layouts=dict(mounted=dict(placements=placed,direction=[.1,1.6,.82]),
        iso=dict(title='ISO 回车 · 独立配列示意',placements=iso,direction=[.64,1.55,1.])),
    closeup=['RedMinus','RedEqual','RedBackspace','BracketLeft','BracketRight','Backslash','YakeyltEnter','SealRed','SmileR3','SmileR2']))
print('Mounted', Counter(by_id[k]['color'] for k in mounted.values()))
