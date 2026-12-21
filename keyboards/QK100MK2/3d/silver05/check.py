"""Compare frozen studio passes, asset dependencies and native results. Read only, apart from report."""
from pathlib import Path
import sys, json, hashlib
from PIL import Image
import numpy as np

def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def tree(p): return {i.relative_to(p).as_posix():sha(i) for i in p.rglob('*') if i.is_file()}
def read(p): return json.loads(p.read_text('utf-8-sig'))
def arr(f): return np.asarray(Image.open(f).convert('RGBA'))
def diff(x,y): return np.abs(x.astype('i')-y).max(axis=2)

def check(t):
    before=t/'before'/'stock-silver'
    after=t/'builds'/'stock-silver'
    verified=t/'verified/assets/keyboards/qk100mk2-silver'
    old,new,checkpack=tree(before),tree(after),tree(verified)
    assert len(old)==len(new)==31 and old.keys()==new.keys()
    assert all(checkpack[k]==v for k,v in new.items())
    assert sha(t/'Studio.html')==sha(t/'latest/QK100Mk2-Studio.html')
    views=['top','typing','front','left','rear']
    changed=[key for key in sorted(new) if old[key]!=new[key]]
    assert all('baked/'+s+'/case.png' in changed for s in views)
    for key in changed:
        assert key.endswith(('/panel.png','/case.png','/atlas.png')),key
        a,b=arr(before/key),arr(after/key)
        assert np.array_equal(a[:,:,3],b[:,:,3]),key
        if key.endswith('/atlas.png'):assert diff(a,b).max()<=1,key
    report={'changed':changed,'assets':new,'exports':tree(t/'latest')}
    for tag,folder in [('old','base'),('new','final')]:
        r=read(t/folder/'readings.json')
        assert set(r)==set(views+['edge','detail'])
        q=r['front']
        report[tag]=dict(deviation=round(abs(q['deck']['q'][2]-235),1),
            faceSpan=round(q['front']['q'][4]-q['front']['q'][0],1),
            samples={pose:{part:z['q'][::2] for part,z in row.items() if isinstance(z,dict)} for pose,row in r.items()})
    report['iterations']={f:read(t/f/'readings.json')['front']['deck']['q'][::2] for f in 'abcd'}
    report['new']['spanDeficit']=max(0,60-report['new']['faceSpan'])
    report['old']['spanDeficit']=max(0,60-report['old']['faceSpan'])
    checks=report['checks']={}
    for k in ('maskDiff','alphaDiff','cameraDiff'):
        checks[k]=sum(row[k] for row in r.values())
        assert checks[k]==0
    checks['keys']=sum(z['keys']['changed'] for z in r.values())
    checks['clip']=max(item['white'] for row in r.values() for part,item in row.items() if isinstance(item,dict) and part!='keys')
    checks['otherFront']=0
    for pose in r:
        name=pose+'.png'
        final=arr(t/'final'/name)
        assert diff(final,arr(t/'d'/name)).max()<=1
        delta=diff(final,arr(t/'base'/name))
        mask=arr(t/'final'/(pose+'-mask.png'))
        # The reverse has two translucent legends over alloy, tested visually.
        if pose!='rear':
            checks['otherFront']+=int(((delta>2)&(mask==[0,0,0,255]).all(axis=2)).sum())
    assert checks['keys']==checks['otherFront']==0 and checks['clip']<.001
    checks['otherSKUs']=max(int(diff(arr(t/sku/'base'/pose),arr(t/sku/'final'/pose)).max())
        for sku in ['stock-pink','stock-blue'] for pose in ['front.png','typing.png'])
    assert checks['otherSKUs']<=1
    native=report['native']=read(t/'verification.json')
    pressed=read(t/'pressed.json')
    frames=[x for data in pressed.values() for x in data]
    assert len(native)==5 and len(frames)==48 and all(x['key']>0 for x in frames)
    checks['mae']=max(z['mae'] for z in native.values())
    checks['stray']=sum(x['other'] for x in frames)
    rgb=read(t/'rgb/stock-silver/report.json')['views']
    assert set(rgb)==set(views)
    for v in rgb.values():
        assert all(v['widths'][w]['rainbowPixels']>0 and v['widths'][w]['arrivalAtDistant']>0 for w in ['640','1010'])
    assert checks['mae']<2 and checks['stray']==0
    print(checks)
    return report
if __name__=='__main__':
    report=check(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
