"""Offline verification of the assembled KeycapPet views. No keyboard hooks.
python check.py work/qk100/perspective/rgb/qa --exe path/to/KeycapPet.exe --builds PATH
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import subprocess
from PIL import Image
import numpy as np
from led import GROUPS, VIEWS, read, save, image, digest, profile


def run(exe,pack,view,dest,width,scenario):
    state,mode,t,events=scenario
    args=[str(exe),'--self-test-view',str(pack),view,str(dest),str(width),'color','100',
          state,mode,str(t)]+([events] if events else [])
    sub=subprocess.run(args,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=90)
    assert sub.returncode==0,(args,sub.returncode,sub.stderr[:100])
    with Image.open(dest) as file:
        assert file.width==width and file.mode=='RGBA'
        return np.asarray(file)


def data(pack,view):
    keys=read(pack/'layout.json')['keys']
    led=read(pack/'baked/leds.json')
    assert led==profile(keys), 'Lighting parameters or physical layout differ from the approved profile'
    codes=[k['code'] for k in keys]
    assert len(keys)==len(set(codes))==100
    assert [k['code'] for k in led['keys']]==codes
    assert all((a['x'],a['z'])==(k['centerXmm'],k['centerZmm']) for a,k in zip(led['keys'],keys))
    folder=pack/'baked'/view
    spec=read(folder/'view.json')
    assert set(k['code'] for k in spec['keys'])==set(codes)
    plate=image(folder/'led-plate.png')
    assert plate.shape[:2]==(spec['height'],spec['width'])
    assert not np.any((plate[:,:,1]>0)&((plate[:,:,0]==0)|(plate[:,:,0]>100)))
    assert not np.any((plate[:,:,1]>0)&(image(folder/'case.png')[:,:,3]<245))
    with Image.open(folder/'led-atlas.png') as f: weight=np.asarray(f.convert('L'))
    alpha=image(folder/'atlas.png')[:,:,3].copy()
    assert alpha.shape==weight.shape
    assert not np.any((alpha==0)&(weight>0))
    # Compose address labels in the same order as the native compositor.
    # Do not count pixels from a switch well hidden by another opaque key.
    ids=np.where(plate[:,:,1]>10,plate[:,:,0],0).astype('u1')
    for k in spec['keys']:
        frames=k['frames']
        if not frames: continue
        assert len(frames)==7
        for x,y,w,h,dx,dy in frames:
            assert min(x,y,w,h,dx,dy)>=0
            assert x+w<=alpha.shape[1] and y+h<=alpha.shape[0] and dx+w<=spec['width'] and dy+h<=spec['height']
        x,y,w,h,dx,dy=frames[0]
        region=np.s_[y:y+h,x:x+w]
        part=ids[dy:dy+h,dx:dx+w]
        part[alpha[region]>10]=0
        part[(alpha[region]==255)&(weight[region]>10)]=codes.index(k['code'])+1
    scores=np.bincount(ids.ravel(),minlength=101)[1:]
    # Select exposed controls in two distinct sectors. Argmax makes the
    # negative control robust even on nearly rear-facing camera angles.
    def best(xmin,xmax):
        pool=[i for i,k in enumerate(keys) if xmin<k['centerXmm']<xmax and k['u']<2 and k['v']==1]
        return max(pool,key=lambda i:scores[i])
    a,b=best(-157,-43),best(43,153)
    if min(scores[a],scores[b])==0:
        # Only a rear/underside pose can legitimately hide the entire LED source.
        if view!='rear' or np.any(weight) or np.any(plate[:,:,1]):
            raise AssertionError((view,'Missing visible RGB in one sector',scores))
    ka,kb=led['keys'][a],led['keys'][b]
    arrive=(abs(ka['x']-kb['x'])+abs(ka['z']-kb['z']))/led['speedMmPerSecond']
    return ids,a,b,codes[a],codes[b],arrive,led['attack'],bool(np.any(alpha))


def verify(exe,pack,view,base,widths):
    ids,source,dest,a,b,delay,attack,has_keys=data(pack,view)
    t=round(attack+.01,5)
    peak=round(delay+t,6)
    scenarios={
        'off':('-', 'off',0,None),
        'rainbow':('-', 'rainbow',.14,None),
        'rainbow2':('-', 'rainbow',.77,None),
        'held':(a+'=6,'+b+'=6','off',0,None),
        'heldRainbow':(a+'=6,'+b+'=6','rainbow',.14,None),
        'mid':(a+'=3','off',0,None),
        'idle':('-', 'ripple',.1,None),
        'start':('-', 'ripple',t,a+'@0'),
        'arrive':('-', 'ripple',peak,a+'@0'),
        'double':('-', 'ripple',t,a+'@0,'+b+'@0.003'),
        'settled':('-', 'ripple',1.55,a+'@0,'+b+'@0.003')
    }
    report={'source':a,'distant':b,'travelSeconds':delay,'events':scenarios,'widths':{},
            'addresses':int(np.count_nonzero(np.bincount(ids.ravel())[1:]))}
    for wi,width in enumerate(widths):
        folder=base/view/str(width)
        folder.mkdir(exist_ok=True,parents=True)
        def capture(name):
            return run(exe,pack,view,folder/(name+'.png'),width,scenarios[name])
        present=list(scenarios) if wi==0 else ['off','rainbow','start','arrive']
        with ThreadPoolExecutor(max_workers=3) as pool:
            frames=dict(zip(present,pool.map(capture,present)))
        rest=frames['off']
        for name,frame in frames.items():
            ref=frames['held'] if name.startswith('held') else rest
            if name!='mid':assert np.array_equal(frame[:,:,3],ref[:,:,3]),(view,name,'alpha')
        def diff(p,q='off'):
            return np.abs(frames[p][:,:,:3].astype('i2')-frames[q][:,:,:3]).max(axis=2)
        if report['addresses']==0:
            assert view=='rear'
            for name in present:
                ref='held' if name=='heldRainbow' else 'off'
                if has_keys and name in ('held','mid'): continue
                assert np.array_equal(frames[name],frames[ref]),(view,name,'blocked emissive pixels leaked')
            report['widths'][width]={'occluded':True,'rainbowPixels':0}
            print(base.name,view,width,'LEDs fully occluded',flush=True)
            continue
        address=np.asarray(Image.fromarray(ids).resize((width,rest.shape[0]),Image.Resampling.NEAREST))
        src=address==source+1
        dst=address==dest+1
        s=diff('start')
        r=diff('arrive')
        assert src.any() and dst.any(),(view,a,b,width,'empty sensor region')
        summary={'startAtSource':int(np.max(s[src])),'startAtDistant':int(np.max(s[dst])),
                 'arrivalAtDistant':int(np.max(r[dst])),'rainbowPixels':int((diff('rainbow')>=2).sum())}
        assert summary['startAtSource']>=3 and summary['arrivalAtDistant']>=3 and summary['startAtDistant']==0,(view,a,b,width,summary)
        assert summary['rainbowPixels']>0
        if wi==0:
            assert np.array_equal(rest,frames['idle']) and np.array_equal(rest,frames['settled'])
            assert diff('rainbow2','rainbow').any() and diff('heldRainbow','held').any()
            assert diff('mid').any() and diff('held','mid').any()
            assert diff('double')[dst].max()>=3 and diff('double')[src].max()>=3
            summary.update(chordLightPixels=int((diff('heldRainbow','held')>=2).sum()),
                           overlapPixels=int((diff('double')>=2).sum()),idleMismatch=0)
        report['widths'][width]=summary
        print(base.name,view,width,a,b,summary,flush=True)
    save(base/view/'events.json',report)
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--exe',type=Path,required=True)
    parser.add_argument('--group',choices=GROUPS)
    roots=parser.add_mutually_exclusive_group(required=True)
    roots.add_argument('--pack',type=Path)
    roots.add_argument('--builds',type=Path)
    parser.add_argument('--views',choices=VIEWS,nargs='+',default=VIEWS)
    parser.add_argument('--widths',type=int,nargs='+',default=[640,1010])
    args=parser.parse_args()
    if args.pack and not args.group:parser.error('specify --group when testing a single --pack')
    for group in [args.group] if args.group else GROUPS:
        root=args.pack or args.builds/group
        report={'executable':digest(args.exe),'group':group,'ledProfile':digest(root/'baked/leds.json'),'views':{}}
        for view in args.views:
            report['views'][view]=verify(args.exe,root,view,args.output/group,args.widths)
            save(args.output/group/'report.json',report)
