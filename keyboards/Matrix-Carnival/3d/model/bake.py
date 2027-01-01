"""Seven physically projected poses for each key of Matrix-Carnival."""
from pathlib import Path
from graphlib import TopologicalSorter, CycleError
from itertools import combinations
import json,sys,subprocess,os
import numpy as np
from PIL import Image
W,H,N=1680,720,84
ROOT=Path(os.environ.get('KEYCAPPET_ASSETS',Path(__file__).resolve().parents[4]))
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
def layers(d,f):
    out=[]
    with (d/f'pose{f}.bin').open('rb') as src:
        for k in range(N):
            x,y,w,h=map(int,np.fromfile(src,'<i4',4))
            a,b=np.fromfile(src,'u1',w*h*2).reshape(2,h,w)
            assert np.all(a>=b) and x>=0 and y>=0 and x+w<=W and y+h<=H
            out.append((x,y,w,h,a,b))
        assert not src.read(1)
    return out

def overlap(key,other):
    x,y,w,h,a,b=key
    u,v,r,s,c,e=other
    l,t=max(x,u),max(y,v)
    right,bottom=min(x+w,u+r),min(y+h,v+s)
    if l>=right or t>=bottom:return None
    p=np.s_[t-y:bottom-y,l-x:right-x]
    q=np.s_[t-v:bottom-v,l-u:right-u]
    mask=(a[p]>0)&(c[q]>0)
    if not mask.any():return None
    return int(b[p][mask].sum())-int(e[q][mask].sum())

def plan(d):
    cam=read(d/'camera.json')
    assert (cam['width'],cam['height'],cam['travel'],len(cam['keys']))==(W,H,3.6,N)
    graph={i:set() for i in range(N)}
    votes={}
    jobs=[]
    for f in (0,6,3,1,2,4,5):
        tiles=layers(d,f)
        edges={i:set() for i,t in enumerate(tiles) if t[2]}
        for i,j in combinations(edges,2):
            delta=overlap(tiles[i],tiles[j])
            if delta is None:continue
            votes[i,j]=votes.get((i,j),0)+delta
            edges[i].add(j)
            edges[j].add(i)
        colors={}
        while len(colors)<len(edges):
            adj=lambda i:{colors[j] for j in edges[i] if j in colors}
            i=max((k for k in edges if k not in colors),key=lambda k:(len(adj(k)),len(edges[k])))
            colors[i]=next(c for c in range(N) if c not in adj(i))
        for c in sorted(set(colors.values())):
            members=[i+1 for i in edges if colors[i]==c]
            jobs.append(dict(name=f'caps{f}_{c}',members=members,pose=f,samples=28 if f==0 else 16 if f==6 else 10))
    for (i,j),delta in sorted(votes.items(),key=lambda pair:-abs(pair[1])):
        if not delta:continue
        near,far=(i,j) if delta>0 else (j,i)
        graph[near].add(far)
        try:TopologicalSorter(graph).prepare()
        except CycleError:
            graph[near].remove(far)
            if abs(delta)>255*15:raise
    save(d/'order.json',list(TopologicalSorter(graph).static_order()))
    save(d/'groups.json',jobs)
    print(d.name,len(jobs),[len(j['members']) for j in jobs if not j['pose']],flush=True)

def depth(cache):
    # Reuse the same 3x3 subpixel rasterizer as QK60HE. It reads both
    # dimensions from geom.bin, but uses a fixed number of key slots.
    src=ROOT/'keyboards/QK60HE/3d/studio/KeyDepth.cs'
    text=src.read_text(encoding='utf-8-sig')
    assert text.count('Count=61,')==1 and 'Stops=6' in text
    (cache/'MatrixDepth.cs').write_text(text.replace('Count=61,','Count=84,'),encoding='utf8')
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    subprocess.run([compiler,'/nologo','/optimize+','/platform:x64','/out:MatrixDepth.exe',
                    'MatrixDepth.cs'],cwd=cache,check=True)
    views=[p.parent for p in sorted(cache.glob('*/*/camera.json')) if p.parents[1].name in ['C06', 'C08', 'C13', 'C23']]
    subprocess.run([cache/'MatrixDepth.exe',*views],check=True)
    for d in views:plan(d)

def rgba(p):
    with Image.open(p) as im:
        assert im.size==(W,H) and im.mode=='RGBA',p
        a=np.array(im)
    assert not (a[[0,-1],:,3].any() or a[:,[0,-1],3].any()),p
    return a

def tile(im,alpha):
    out=im.copy()
    # Cycles and geometry coverage use different sample positions. Extend
    # edge colour for subpixels that no camera ray hit, without widening alpha.
    valid=(im[:,:,3]>0)&(alpha>0)
    missing=(alpha>0)&~valid
    count=int(missing.sum())
    for _ in range(3):
        if not missing.any():break
        mask=np.pad(valid,1)
        pix=np.pad(out,((1,1),(1,1),(0,0)))
        h,w=alpha.shape
        for i,j in ((0,1),(2,1),(1,0),(1,2),(0,0),(0,2),(2,0),(2,2)):
            sel=missing&mask[i:i+h,j:j+w]
            out[sel]=pix[i:i+h,j:j+w][sel]
            valid[sel]=True
            missing[sel]=False
    assert not missing.any(), 'Uncovered key geometry'
    out[:,:,3]=alpha
    out[alpha==0]=0
    return out,count

def pack(tiles):
    width=3072
    x=y=bottom=1
    for frame,data in sorted(tiles,key=lambda t:-t[0][3]):
        _,_,w,h,_,_=frame
        if x+w+1>width:x,y=1,bottom
        frame[:2]=[x,y]
        x+=w+1
        bottom=max(bottom,y+h+1)
    assert width*bottom<=33554432
    atlas=np.zeros((bottom,width,4),'u1')
    for (x,y,w,h,_,_),data in tiles:atlas[y:y+h,x:x+w]=data
    return atlas

def build(d,dest):
    view=d.name
    info=read(d/'camera.json')
    order=read(d/'order.json')
    assert sorted(order)==list(range(N)) and info['view']==view
    specs=[dict(code=code,frames=[]) for code in info['keys']]
    body=rgba(d/'case.png')
    fixed=np.fromfile(d/'static.bin','u1').reshape(H,W)
    err=int(np.count_nonzero((body[:,:,3]>=128)!=(fixed>0)))
    assert err<1200,(view,'case mismatch',err)
    jobs=read(d/'groups.json')
    tiles=[]
    covered=filled=0
    for f in range(7):
        keys=layers(d,f)
        sources={}
        for job in jobs:
            if job['pose']!=f:continue
            source=rgba(d/(job['name']+'.png'))
            for k in job['members']:
                assert k-1 not in sources
                sources[k-1]=source
        for i,(x,y,w,h,a,_) in enumerate(keys):
            frame=[0,0,w,h,x,y]
            specs[i]['frames'].append(frame)
            if not w:continue
            region=sources[i][y:y+h,x:x+w]
            image,n=tile(region,a)
            covered+=int((a>0).sum())
            filled+=n
            tiles.append((frame,image))
    assert filled<.01*covered,(view,filled,covered)
    for key in specs:
        if not any(frame[2] for frame in key['frames']):key['frames']=[]
    spec=dict(version=1,width=W,height=H,keys=[specs[i] for i in order])
    if view=='left':
        left=read(Path(__file__).with_name('left-view.json'))
        assert all(abs(left[k]-a)<.001 for k,a in zip(('azimuth','elevation','roll'),info['angles']))
        spec['leftView']=left
    dest.mkdir(exist_ok=True,parents=True)
    # Shelf packing fills in each frame's atlas origin before serialization.
    atlas=pack(tiles)
    assert all(fr[0]>0 and fr[1]>0 for fr,_ in tiles)
    Image.fromarray(atlas).save(dest/'atlas.png',compress_level=5)
    # Blender embeds the .blend path in PNG text fields. Only export pixels.
    clean=dest/'case.png'
    Image.fromarray(body).save(clean,compress_level=5)
    if not np.array_equal(rgba(clean),body):
        raise ValueError(f'Case pixel mismatch: {view}')
    save(dest/'view.json',spec)
    print(d.parent.name,view,'tiles',len(tiles),'case delta',err,
          'edge extensions',filled,'/',covered,flush=True)

def assemble(cache,output):
    board=Path(__file__).resolve().parents[2]
    options=read(board/'assemblies.json')['assemblies']
    for name,combo in [('C06', 'almond-geometry'), ('C08', 'linen-earth-tones'), ('C13', 'turquoise-analog-dreams'), ('C23', 'sunflower-godzilla')]:
        if not (cache/name).is_dir():continue
        assembly=next(a for a in options if a['combination']==combo)
        layout=read(board/assembly['layout'])
        assert layout['frames']==7
        for view in assembly['capabilities']['views']:
            src=cache/name/view
            assert read(src/'camera.json')['keys']==sorted(k['code'] for k in layout['keys'])
            build(src,output/combo/'baked'/view)

if __name__=='__main__':
    task,folder,*args=sys.argv[1:]
    cache=Path(folder).resolve()
    if task=='depth':depth(cache)
    elif task=='bake':assemble(cache,Path(args[0]).resolve())
    else:raise ValueError(task)
