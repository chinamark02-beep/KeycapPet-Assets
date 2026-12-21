"""Test projected visibility, inter-key order and optional final atlas registration."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image

VIEWS=('typing','top','front','left','rear')
W,H=32,14
rects=[
    (0,1,0,0,31,14,.95,0,.95),
    (0,3,0,0,2,14,.15,0,.15),
    (0,4,11,2,13,8,.15,0,.15),
    (0,5,23,2,24,8,.15,0,.15),
    (1,9,0,1,8,9,.5,12,.25),
    (2,9,4,1,13,7,.4,0,.4),
    (3,9,17.33,7.21,21.33,9.79,.84,0,.84),
    (4,9,23,2,24,8,.65,0,.65)]

def make(folder,far):
    folder.mkdir(exist_ok=True)
    (folder/'zfar.txt').write_text(str(far))
    with (folder/'geom.bin').open('wb') as f:
        f.write(struct.pack('<3i',W,H,len(rects)))
        for k,kind,x,y,r,b,z,d,z1 in rects:
            f.write(struct.pack('<4i',k,kind,4,2))
            for xx,yy in [(x,y),(x,b),(r,b),(r,y)]:
                f.write(struct.pack('<6f',xx,yy,z,xx+d,yy,z1))
            f.write(struct.pack('<6i',0,1,2,3,2,0))

def decode(folder,frame,width,height):
    with (folder/f'pose{frame}.bin').open('rb') as f:
        for k in range(1,62):
            x,y,w,h=struct.unpack('<4i',f.read(16))
            assert 0<=x<=width-w and 0<=y<=height-h and w>=0 and h>=0, (folder.name,frame,k)
            assert (w==0)==(h==0)
            a=np.frombuffer(f.read(w*h),np.uint8).reshape(h,w)
            b=np.frombuffer(f.read(w*h),np.uint8).reshape(h,w)
            assert (a>=b).all(), (folder.name,frame,k,'visible exceeds isolated')
            if (w and h):
                assert min(a[:,0].max(),a[0,:].max(),a[:,-1].max(),a[-1,:].max())>0
            yield k,x,y,a,b
        assert f.read(1)==b''

def test(folder,far):
    yy,xx=(np.mgrid[0:3*H,0:3*W]+.5)/3
    stat=np.zeros(xx.shape,np.uint8)
    Z=np.full(xx.shape,2.)
    for k,kind,x,y,r,b,z,d,z1 in rects:
        if k: continue
        mask=(x<=xx)&(xx<r)&(y<=yy)&(yy<b)&(Z>z)
        stat[mask]=kind; Z[mask]=z
    assert np.array_equal(np.fromfile(folder/'static.bin',np.uint8).reshape(H,W),stat[1::3,1::3])
    for i in range(7):
        omni=Z.copy()
        front=np.zeros_like(stat)
        solo={}
        for k,kind,x,y,r,b,z,d,z1 in rects:
            if not k: continue
            t=i/6
            frac=t if not far else t*(far-z)/((1-t)*(far-z1)+t*(far-z))
            depth=z+(z1-z)*frac
            mask=(x+d*frac<=xx)&(xx<r+d*frac)&(y<=yy)&(yy<b)&(Z>depth)
            solo[k]=mask
            m=mask & (omni>depth)
            omni[m]=depth; front[m]=k
        for k,x,y,a,b in decode(folder,i,W,H):
            for actual,mask in [(a,solo.get(k,front==-1)),(b,front==k)]:
                out=np.zeros((H,W),np.uint8)
                out[y:y+a.shape[0],x:x+a.shape[1]]=actual
                expected=np.rint(mask.reshape(H,3,W,3).mean(axis=(1,3))*255).astype(np.uint8)
                assert np.array_equal(out,expected),(folder.name,i,k,np.argwhere(out!=expected)[:5])
    print('PASS',folder.name,'all keys all poses')

def inspect_atlas(folder,info,order,stat,body):
    view=json.loads((folder/'view.json').read_text(encoding='utf8'))
    if folder.name=='left':
        assert view['leftView']==info['leftView'], 'Atlas camera does not match the captured camera'
    assert (view['width'],view['height'])==(1680,720)
    assert [r['code'] for r in view['keys']]==[info['keys'][k] for k in order],folder.name
    spec={r['code']:r['frames'] for r in view['keys']}
    with Image.open(folder/'case.png') as im:
        assert np.array_equal(np.array(im),body[112:832]),(folder.name,'case differs from crop')
    with Image.open(folder/'led-plate.png') as im:
        field=np.array(im)
    assert field.shape==(720,1680,3)
    lit=field[:,:,1]>0
    assert lit.any() and np.all(stat[112:832][lit]>=2), (folder.name,'case light leak')
    assert np.all(body[112:832,:,3][lit]>244), (folder.name,'outside light')
    assert np.all((field[:,:,0][lit]>=1)&(field[:,:,0][lit]<=61)), (folder.name,'LED address')
    with Image.open(folder/'atlas.png') as im:
        alpha=np.array(im.getchannel('A'))
    with Image.open(folder/'led-atlas.png') as im:
        light=np.array(im)
    assert light.shape==alpha.shape and np.all(light[alpha==0]==0), (folder.name,'cap light leak')

    def check(i,k,x,y,a):
        code=info['keys'][k-1]
        frames=spec[code]
        if not frames:
            assert a.size==0,(folder.name,code,'unexpectedly empty')
            return
        assert len(frames)==7,(folder.name,code,len(frames))
        u,v,w,h,dx,dy=frames[i]
        assert (h,w)==a.shape,(folder.name,code,i,'crop size')
        if not a.size:return
        assert u>=0 and v>=0 and (dx,dy)==(x,y-112), (folder.name,code,i,'offset')
        assert np.array_equal(alpha[v:v+h,u:u+w],a),(folder.name,code,i,'alpha')
        assert light[v:v+h,u:u+w].any(),(folder.name,code,i,'unlit tile')
    return check

def actual(folder,source,baked):
    info=json.loads((folder/'camera.json').read_text())
    assert info['camera']==folder.name and len(set(info['keys']))==61
    assert info['source']==source, (folder.name,'stale source')
    w,h=info['width'],info['height']
    assert (w,h)==(1680,944) and abs(info['travel']-3.4)<.001
    stat=np.fromfile(folder/'static.bin',np.uint8).reshape(h,w)
    assert set(np.unique(stat))<=set(range(6))
    output=[]
    record={'static':np.bincount(stat.ravel()).tolist()}
    if folder.name=='left':
        spec=json.loads((Path(__file__).resolve().parents[5]/'src/three/left-view.json').read_text(encoding='utf8'))
        assert spec==info['leftView']
        m=np.array(info['world'])
        d=m[:3,2]
        # Desk coordinates (Blender Z up). Solve the angles from the actual camera basis.
        angles=np.degrees([np.arctan2(d[0],-d[1]),np.arcsin(d[2]),np.arctan2(m[2,0],m[2,1])])
        assert np.allclose(angles,[spec[k] for k in ('azimuth','elevation','roll')],atol=.001,rtol=0)
        bounds=np.array(info['boundsM'])
        distance=2.1*np.linalg.norm(bounds[1]-bounds[0])
        assert np.allclose(m[:3,3],bounds.mean(axis=0)+d*distance,atol=1e-6)
        # X is common to the desk and keyboard axes, with coordinates in mm.
        # Check the perspective denominator and normalized X/Y projection slopes.
        clip=np.array(info['clip'])
        assert np.allclose([clip[0,0]/np.linalg.norm(clip[0,:3]),clip[1,0]/np.linalg.norm(clip[1,:3]),-1000*clip[3,0]],m[0,:3],atol=1e-6)
        record['leftDegrees']=dict(zip(('azimuth','elevation','roll'),angles.tolist()))
    order=json.loads((folder/'order.json').read_text())
    assert sorted(order)==list(range(61))
    with Image.open(folder/'plate.png') as im:
        body=np.array(im)
    assert body.shape==(h,w,4)
    matte=body[:,:,3]>127
    iou=(matte & (stat>0)).sum()/(matte | (stat>0)).sum()
    record['caseAlphaIoU']=round(float(iou),7)
    assert iou>.995,(folder.name,iou)
    packed=inspect_atlas(baked/folder.name,info,order,stat,body) if baked else None
    checked=0
    for i in range(7):
        area=vis=0
        total=np.zeros((h,w),np.uint16)
        keys=0
        tiles=list(decode(folder,i,w,h))
        idmap=np.zeros((h,w),np.uint8)
        for j in order:
            k,x,y,a,b=tiles[j]
            if packed:packed(i,k,x,y,a)
            keys+=int(a.size>0)
            area+=int(a.sum());vis+=int(b.sum())
            total[y:y+a.shape[0],x:x+a.shape[1]]+=(b.astype(np.uint16)*9+127)//255
            idmap[y:y+a.shape[0],x:x+a.shape[1]][a>=128]=k
        for k,x,y,a,b in tiles:
            test=idmap[y:y+a.shape[0],x:x+a.shape[1]][b==255]
            assert np.all(test==k),(folder.name,i,k)
            checked+=len(test)
        # Each of the nine subpixels can belong to only one frontmost key.
        # Reconstruct sample counts before summing to remove rounding error.
        assert total.max()<=9,(folder.name,i,'duplicated front sample')
        visible={info['keys'][k-1] for k,_,_,_,b in tiles if b.any()}
        expected={'Fn','Enter','ShiftRight'} if folder.name=='rear' else set(info['keys'])
        assert visible==expected,(folder.name,i,'unexpected visibility',visible^expected)
        output.append((keys,round(area/255),round(vis/255)))
    record.update(orderSamples=checked,wrongOrder=0,poses=output)
    print(folder.name,'full coverage checks',checked,'plate IoU',record.get('caseAlphaIoU'))
    return record

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--source',type=Path,default=Path(__file__).with_name('QK60HE-Press.blend'))
    p.add_argument('--views',nargs='+',choices=VIEWS,default=VIEWS)
    p.add_argument('--rasterizer',type=Path,help='Run analytic fixtures through the compiled KeyDepth.exe')
    p.add_argument('--baked',type=Path,help='Check the packed baked/ directory as well')
    p.add_argument('--report',type=Path,help='Optional machine-readable report')
    args=p.parse_args()
    if not __debug__:p.error('Run Python without -O to enable checks.')
    source=hashlib.sha256(args.source.read_bytes()).hexdigest()
    if args.rasterizer:
        with tempfile.TemporaryDirectory(dir=args.cache) as tmp:
            persp,ortho=Path(tmp)/'persp',Path(tmp)/'ortho'
            make(persp,1.25)
            make(ortho,0)
            subprocess.run([str(args.rasterizer.resolve()),str(persp),str(ortho)],check=True)
            test(persp,1.25)
            test(ortho,0)
    results={name:actual(args.cache/name,source,args.baked) for name in args.views}
    print('PASS',sum(r['orderSamples'] for r in results.values()),'interior samples')
    if args.report:
        report=dict(source=source,analytic=bool(args.rasterizer),atlas=bool(args.baked),views=results)
        args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main()
