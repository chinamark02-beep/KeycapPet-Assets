"""Bake a registered photographic plate into the stock KeycapPet view format."""
from common import *
from align import align,smooth,gradients
import shutil,time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from bake import layers
def nearest(valid):
    # OpenCV labels non-zero pixels with their nearest valid sample index.
    if not valid.any():raise ValueError('Empty sample mask')
    _,labels=cv.distanceTransformWithLabels((~valid).astype('u1'),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
    ids=np.zeros(labels.max()+1,'i4')
    ids[labels[valid]]=np.flatnonzero(valid)
    return ids[labels]
def spread(arr,valid):
    if valid.all():return arr
    return arr.reshape(-1,arr.shape[-1])[nearest(valid)]
def weighted(delta,mask,sigma,prior,weight):
    num=smooth(delta*mask[...,None],sigma)
    den=smooth(mask,sigma)[...,None]
    return (num+prior*weight)/(den+weight)
def gain(src,pic):
    return np.log((pic.astype('f')+26)/(src.astype('f')+26)).clip(-1.32,1.28)
def shade(src,field):
    return np.clip(np.rint((src.astype('f')+26)*np.exp(field)-26),0,255).astype('u1')
def correction(original,photo,visible,prior,chassis=False):
    # Photo supplies spatially varying direct colour and reflections. At
    # conflicting edges estimate incident light locally and retain the CAD
    # print/geometry. Do not expose background colours on moving silhouettes.
    observed=gain(original,photo)
    conf=visible.astype('f')/255
    inner=cv.erode(conf,np.ones((5,5) if chassis else (3,3),'u1'),borderType=cv.BORDER_CONSTANT,borderValue=0)
    w=conf*.12+inner*.88
    coarse=weighted(observed,w,5.2,prior,.055)
    deviation=np.max(abs(observed-coarse),axis=-1)
    robust=w/(1+(deviation/.355)**4)
    soft=weighted(observed,robust,2.85,coarse,.045)
    # Near a divergent fine edge (letter, rim, key seam) keep its existing
    # high frequencies. Smooth material regions can use the photograph itself.
    contrast=abs(grey(original).astype('f')-smooth(grey(original).astype('f'),1.6))
    newcontrast=abs(grey(photo).astype('f')-smooth(grey(photo).astype('f'),1.6))
    residual=np.max(abs(observed-soft),axis=2)
    limit=.46/(1+.018*(contrast+newcontrast))
    accept=inner/(1+(residual/limit)**4)
    if chassis:accept*=.92
    # Local correlation of band-pass detail detects lettering or seams that
    # the generator moved. Retain the original engraving/print at those sites;
    # transfer only the photographic envelope instead of printing a ghost.
    base=grey(original).astype('f')
    shot=grey(photo).astype('f')
    x=base-smooth(base,2.1)
    y=shot-smooth(shot,2.1)
    varx=smooth(x*x,3.8)
    vary=smooth(y*y,3.8)
    ncc=smooth(x*y,3.8)/np.sqrt((varx+2)*(vary+2))
    textured=np.clip((varx+vary-12)/64,0,1)
    agree=1-textured*(1-np.clip((ncc-.42)/.45,0,1))
    direct=soft+(observed-soft)*accept[...,None]
    envelope=weighted(observed,robust,6.1,coarse,.08)
    field=envelope+(direct-envelope)*agree[...,None]
    if not chassis and np.any(inner>.4):
        known=conf>.45
        filled=spread(field,known)
        # The back of a cap can emerge as a neighbour descends. Extend
        # lighting, never the photographed artwork, into hidden sidewalls.
        field=np.where(known[...,None],field,.50*smooth(filled,3.8)+.50*coarse)
    return np.ascontiguousarray(field,dtype='f')
def region(arr,fr):
    x,y,w,h=fr[:4]
    return arr[y:y+h,x:x+w]
def render(out,v,stage):
    spec=read(out/'view.json')
    base=Image.open(out/'case.png').convert('RGBA')
    atlas=Image.open(out/'atlas.png')
    for k in spec['keys']:
        if not k['frames']:continue
        x,y,w,h,l,t=k['frames'][0]
        if w:base.alpha_composite(atlas.crop((x,y,x+w,y+h)),(l,t))
    base.save(stage/'rest.png',compress_level=3)
    return np.asarray(base)
def bake(ed,v):
    d,photo,ref,case=paths(ed,v)
    if not (d/'registered.png').exists():align(ed,v)
    data=read(d/'registration.json')
    if v!='rear' and max(data['initial'],data['refined'])<.48:raise ValueError((ed,v,'Poor alignment',data))
    cache=work/ed/v
    order=read(cache/'camera.json')['keys']
    spec=read(case/'view.json')
    idx={k['code']:k['frames'] for k in spec['keys']}
    assert set(order)==set(idx) and len(order)==88
    body=np.array(Image.open(case/'case.png'))
    atlas=np.array(Image.open(case/'atlas.png'))
    original=atlas.copy()
    pic=rgb(d/'registered.png')
    reference=resize(rgb(ref))
    matte=body[:,:,3].copy()
    mask0=layers(cache,0)
    for x,y,w,h,a,b in mask0:
        if w:
            part=matte[y:y+h,x:x+w]
            part[:]=np.minimum(part,255-a)
    if v=='rear':
        # Both assembled boards share the same chassis and lens. Reuse the most
        # accurate registration for exposed case surfaces, keeping the original
        # cap slivers from each edition and their own photo on those slivers.
        plate=rgb(here/'Owner'/'rear'/'registered.png')
        pic[matte>127]=plate[matte>127]
        data['sharedCase']='Owner/rear'
        assert gradients(reference,pic,body[:,:,3]>250)>.59
    indoor=(body[:,:,3]>=250).astype('f')
    globalLight=weighted(gain(reference,pic),indoor,12,0,.025)
    caseLight=correction(body[:,:,:3],pic,matte,globalLight,True)
    body[:,:,:3]=shade(body[:,:,:3],caseLight)
    body[body[:,:,3]==0]=0
    fields={}
    for i,(x,y,w,h,full,visible) in enumerate(mask0):
        if not w:continue
        fr=idx[order[i]][0]
        assert fr[2:]==[w,h,x,y]
        r=region(original,fr)
        assert np.array_equal(r[:,:,3],full)
        a=correction(r[:,:,:3],pic[y:y+h,x:x+w],visible,globalLight[y:y+h,x:x+w])
        if (full>0).any():a=spread(a,full>0)
        fields[i]=a
    tiles=0
    fallback=0
    with (d/'flow.bin').open('rb') as flows:
        for f in range(7):
            for i,(x,y,w,h,full,b) in enumerate(layers(cache,f)):
                if not w:continue
                frames=idx[order[i]]
                fr=frames[f]
                assert fr[2:]==[w,h,x,y] and np.array_equal(region(original,fr)[:,:,3],full)
                field=fields.get(i)
                if f:
                    flow=np.fromfile(flows,'<f4',count=2*w*h).reshape(h,w,2)
                    ok=np.isfinite(flow[:,:,0])&(full>0)
                    if field is not None and ok.any():
                        if not ok.all():flow=spread(flow,ok)
                        assert abs(flow).max()<40
                        yy,xx=np.indices((h,w),dtype='f')
                        flow[:,:,0]+=xx+x-frames[0][4]
                        flow[:,:,1]+=yy+y-frames[0][5]
                        field=cv.remap(field,flow,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
                    else:
                        field=globalLight[y:y+h,x:x+w]
                        fallback+=int((full>0).sum())
                assert field is not None
                target=region(atlas,fr)
                target[:,:,:3]=shade(target[:,:,:3],field)
                target[full==0]=0
                tiles+=1
        assert not flows.read(1)
    dest=here/'candidate'/styles[ed][0]/'baked'/v
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copy2(case/'view.json',dest/'view.json')
    Image.fromarray(body).save(dest/'case.png',compress_level=6)
    Image.fromarray(atlas).save(dest/'atlas.png',compress_level=6)
    assert np.array_equal(atlas[:,:,3],original[:,:,3])
    comp=render(dest,v,d)
    sel=comp[:,:,3]>=252
    def err(a,b):return round(float(np.abs(a[sel,:3].astype('i2')-b[sel,:3]).mean()),3)
    old=err(reference,pic)
    now=err(comp,pic)
    data.update(photoBefore=old,photoAfter=now,improvement=round(1-now/old,3),tiles=tiles,
                frameAlphaChanged=int(np.count_nonzero(atlas[:,:,3]!=original[:,:,3])),
                microFallbackPixels=fallback,restToCAD=gradients(reference,comp[:,:,:3],sel),restToPhoto=gradients(pic,comp[:,:,:3],sel))
    save(d/'transfer.json',data)
    print('baked',ed,v,old,'->',now,'tiles',tiles,'tiny fallback',fallback,'NCC',data['restToCAD'],data['restToPhoto'],flush=True)
if __name__=='__main__':
 for job in sys.argv[1:]:bake(*job.split('/'))
