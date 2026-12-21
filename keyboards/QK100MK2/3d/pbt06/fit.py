"""Pick exactly one cap per physical switch of the corrected QK100 Mk2."""
from pathlib import Path
import json

here = Path(__file__).resolve().parent
caps = here.parents[3] / 'keycaps'
load = lambda p: json.loads(p.read_text('utf8'))
board = load(here.parent / 'studio/layout.json')['keys']
layout = {x['code']:x for x in board}
assert len(layout)==len(board)==100
combos = {}
for ident, kit in [('nova','Monster-Supernova'),('skyline','TUT-Skyline')]:
    folder = caps / kit
    items = {k['id']:k for k in load(folder/'kit.json')['keys']}
    if ident=='nova':
        alt = load(folder/'presentation.json')['mounted']
        assert len(alt)==48 and set(alt)<=layout.keys()
        assert all(alt['Key'+c]=='C03Key'+c for c in 'QWERTYUIOPASDFGHJKL')
        assert all('Key'+c not in alt for c in 'ZXCVBNM')
        assert alt['Escape']=='C03Escape'
        alt = {**alt,'Fn':'Fn1'}
        # The provided kit has only the TKL heights. Keep the actual legends
        # but borrow the matching one-unit crown from the same set.
        fit = {'End':'F1','Delete':'F1','PageUp':'KeyQ','PageDown':'KeyA'}
    else:
        alt = dict(End='End4',Delete='Delete4',PageUp='PgUp3',PageDown='PgDn2',Fn='Fn1')
        fit = {}
    result = combos[ident] = {}
    for code,b in layout.items():
        art = items[alt.get(code,code)]
        shape = items[fit.get(code,art['id'])]
        targetRow = [4,4,3,2,1,1][b['row']]
        assert shape['row']==targetRow,(ident,code,shape['id'])
        assert (shape['w'],shape['h'])==(art['w'],art['h'])==(b['u'],b['v']),code
        if code in fit:
            assert art['row']!=targetRow and shape['shape']==art['shape']=='standard'
        result[code]=dict(art=art['id'],shape=shape['id'],color=art['color'],row=art['row'],fitRow=targetRow)
    assert len(set(u['art'] for u in result.values()))==100
    print(ident,len(result),'caps,',len(fit),'profile adaptations')
(here/'fit.json').write_text(json.dumps(combos,ensure_ascii=False,indent=2)+'\n','utf8')
