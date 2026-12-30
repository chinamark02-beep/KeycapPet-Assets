"""Evo75 / Tyrian. Physical layout and measured Bézier legend outlines."""
import argparse
from pathlib import Path
import json
import hashlib
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
REFERENCE=ROOT.parents[1]/'keyboards/EVO75/originals/official/s08.png'
PALETTE=dict(mauve='#675470',iris='#DED5E9',lilac='#E9E3ED',berry='#BC649D')
INK=dict(mauve='#FBF8FC',berry='#FFFAFF',iris='#42294E',lilac='#49344F')
ROWS=[4,4,3,2,1,1]
# Pitch here is on the crest plane. Do not use this projection scale for switch centres.
XC=973
CROWN_PITCH=[106.04,106.04,105.55,105.36,105.55,105.55]
YC=[143,285,389,494,598,703]

def write(name,data):
    p=ROOT/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def layout():
    keys=[]
    def add(line,id,x,color='mauve',w=1,label=None):
        shape='homing' if id in ('KeyF','KeyJ') else 'space' if id=='Space' else 'standard'
        k=dict(id=id,section='base',x=x,y=0 if line==0 else line+1/3,w=w,h=1,row=ROWS[line],
               line=line,shape=shape,color=color,label=id if label is None else label)
        if id!='Space':k['art']='art/'+id+'.svg'
        keys.append(k)
    add(0,'Escape',0,'berry',label='Esc')
    for j in range(12): add(0,'F'+str(j+1),1.75+j+.25*(j//4),'iris')
    add(0,'Delete',15)
    for i,(a,b) in enumerate(zip('~!@#$%^&*()_+',chr(96)+'1234567890-=')):
        add(1,['Backquote',*['Digit'+str(i) for i in range(1,10)],'Digit0','Minus','Equal'][i],
            i,'iris' if i else 'mauve',label=a+' '+b)
    add(1,'Backspace',13,w=2)
    add(1,'Home',15)
    add(2,'Tab',0,w=1.5)
    for line,letters,x in [(2,'QWERTYUIOP',1.5),(3,'ASDFGHJKL',1.75),(4,'ZXCVBNM',2.25)]:
        if line==3:add(3,'CapsLock',0,w=1.75,label='Caps Lock')
        if line==4:add(4,'ShiftLeft',0,w=2.25,label='Shift')
        c='iris' if line==2 else 'lilac'
        for i,lab in enumerate(letters):add(line,'Key'+lab,x+i,c,label=lab)
        labels=[('BracketLeft','{ ['),('BracketRight','} ]')] if line==2 else [('Semicolon',': ;'),('Quote','" '+chr(39))] if line==3 else [('Comma','< ,'),('Period','> .'),('Slash','? /')]
        for j,(id,lab) in enumerate(labels):add(line,id,x+len(letters)+j,c,label=lab)
        if line==2:
            add(2,'Backslash',13.5,w=1.5,label='| \\')
            add(2,'PageUp',15,label='PgUp')
        elif line==3:
            add(3,'Enter',12.75,'berry',2.25)
            add(3,'PageDown',15,label='PgDn')
        else:
            add(4,'ShiftRight',12.25,w=1.75,label='Shift')
            add(4,'ArrowUp',14,label='↑')
    for i,(code,label) in enumerate(zip(['ControlLeft','MetaLeft','AltLeft','AltRight','Fn'],['Control','Super','Alt','Alt','Fn'])):
        add(5,code,[0,1.25,2.5,10,11.25][i],w=1.25,label=label)
    add(5,'Space',3.75,'lilac',6.25)
    for i,(code,label) in enumerate(zip(['ArrowLeft','ArrowDown','ArrowRight'],'←↓→')):
        add(5,code,i+13,label=label)
    assert len(keys)==len(set(k['id'] for k in keys))==80
    return sorted(keys,key=lambda k:(k['line'],k['x']))

def catalogue():
    write('kit.json',dict(id='evo75-tyrian',name='EVO75 阳极紫原配',artRoot='2d',palette=PALETTE,
         keys=layout(),artworkCredit='Ticktype / Evoworks Evo75, Anodized Tyrian. Vector interpretation of the official top view.',
         pitchMm=19.05,materialRecipe='3d/finish.json'))
    write('3d/finish.json',dict(name='Evo75 dye sublimated PBT',finish='satin-polymer',metalness=0,roughness=.506,clearcoat=.046,
          clearcoatRoughness=.39,grainTileMm=4.2,scope='Visual approximation of the PBT key finish; not a measured optical property.',
          normalMap='pbt-mould.png',normalScale=.5,roughnessMap='pbt-rough.png',grainProfile='fine',
          normalName='moulded-polymer-microrelief',grainProjection='oblique'))
    write('presentation.json',dict(initial='all',finish='五面热升华 PBT · 原厂高度拟合',closeup=['Semicolon','Quote','BracketLeft','BracketRight','Enter','Backslash','ShiftRight']))


def read_ink(green,k):
    line=k['line']
    scale=CROWN_PITCH[line]
    left=round(XC+(k['x']-8)*scale+20)
    right=round(XC+(k['x']+k['w']-8)*scale-20)
    top=YC[line]-39
    if k['id']=='Delete':left-=2;right+=2
    area=green[top:top+78,left:right]
    iswhite=k['color'] in ('mauve','berry')
    border=2 if k['id']=='Delete' else 3
    cut=area[3:-3,border:-border]
    mid=float(np.median(cut))
    expected=251. if iswhite else 36.
    opacity=np.zeros_like(area)
    opacity[3:-3,border:-border]=np.clip((cut-mid)/(expected-mid),-.15,1.15)
    assert np.max(opacity)>.6,k['id']
    return opacity,(left,top+550,right,top+628),mid

def contours(values):
    # Marching squares with sub-pixel edge crossings and ambiguity resolved at the saddle.
    paths={}
    thresholds=values-.49
    a=thresholds[:-1,:-1];b=thresholds[:-1,1:];c=thresholds[1:,1:];d=thresholds[1:,:-1]
    t=(a>0)*1+(b>0)*2+(c>0)*4+(d>0)*8
    for y,x in zip(*np.where((t>0)&(t<15))):
        f=[a[y,x],b[y,x],c[y,x],d[y,x]]
        corners=[complex(x+.5,y+.5),complex(x+1.5,y+.5),complex(x+1.5,y+1.5),complex(x+.5,y+1.5)]
        hits=[]
        for i in range(4):
            j=(i+1)%4
            if (f[i]>0)!=(f[j]>0):
                p=corners[i]+(corners[j]-corners[i])*(f[i]/(f[i]-f[j]))
                hits.append(complex(round(p.real,5),round(p.imag,5)))
        if len(hits)==4 and (sum(f)>0)!=(f[0]>0):hits.append(hits.pop(0))
        for p,q in zip(hits[0::2],hits[1::2]):
            paths.setdefault(p,[]).append(q)
            paths.setdefault(q,[]).append(p)
    while paths:
        point=next(iter(paths))
        ring=[point]
        while True:
            options=paths.pop(point)
            valid=[q for q in options if q in paths]
            if not valid:break
            point=valid[0]
            ring.append(point)
        if len(ring)>5:yield np.array(ring)

def curve(ring):
    # Remove sub-pixel sampling noise. Quadratic contours retain all independent counters.
    r=ring*.72+.14*(np.roll(ring,1)+np.roll(ring,-1))
    keep=np.abs(2*r-np.roll(r,1)-np.roll(r,-1))>.05
    if np.sum(keep)>5:r=r[keep]
    def point(z):return f'{z.real:.2f} {z.imag:.2f}'
    d='M'+point(.5*(r[-1]+r[0]))+'Q'
    return d+' '.join(point(p)+' '+point((p+q)*.5) for p,q in zip(r,np.roll(r,-1)))+'Z'

def fit(source):
    with Image.open(source) as im:
        assert im.size==(1946,1946)
        green=np.array(im)[550:1390,:,1].astype(float)
    measurements={}
    (ROOT/'2d/art').mkdir(exist_ok=True,parents=True)
    for k in layout():
        if not k.get('art'):continue
        field,window,median=read_ink(green,k)
        color=INK[k['color']]
        polys=list(contours(field))
        assert polys,k['id']
        h,w=field.shape
        points=np.concatenate(polys)
        # Use a consistent crown-safe inset for the widest Delete legend.
        transform=' transform="translate(1.5 0) scale(.957 1)"' if k['id']=='Delete' else ''
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
             f'<path fill="{color}" fill-rule="evenodd"{transform} d="'+''.join(map(curve,polys))+'"/></svg>\n')
        (ROOT/'2d'/k['art']).write_text(svg,encoding='utf8')
        measurements[k['id']]={'windowPx':window,'midGreen':median,'inkComponentsIncludingCounters':len(polys),
              'boundsPx':[round(min(points.real),2),round(min(points.imag),2),round(max(points.real),2),round(max(points.imag),2)]}
    write('2d/registration.json',dict(sheet=REFERENCE.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
          dimensions=[1946,1946],legendInk=INK,measurements=measurements))
    return measurements

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,default=REFERENCE)
    args=parser.parse_args()
    catalogue()
    data=fit(args.source)
    print(len(data),'vector legends, 80 keys')
    print(', '.join(k+' '+str(v['inkComponentsIncludingCounters']) for k,v in data.items()))
