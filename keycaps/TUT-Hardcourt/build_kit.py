"""Reconstruct TUTKEYS x nil design Hard court from the supplied layout sheet."""
from pathlib import Path
from collections import Counter
import json
import string

home=Path(__file__).resolve().parent
art=home/'2d/art'
art.mkdir(parents=True,exist_ok=True)
font=json.loads((home.parent/'Kick75-nSA/2d/glyphs.json').read_text('utf8'))
palette=dict(court='#1998ef',ivory='#fafafa',volt='#c5ed0e',clay='#cd580d',grass='#108830',
             aqua='#008edc',ice='#d7f3fe',glasslime='#c5ef08')
white='#ffffff'
yellow='#f2ff37'
blue='#087fd5'
keys=[]
pitch=151.2

def path(d,c,thick=0):
    if thick:
        return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{thick}" stroke-linecap="round" stroke-linejoin="round"/>'
    return f'<path d="{d}" fill="{c}"/>'

def dot(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'

def group(x,y,s,body,degrees=0):
    return f'<g transform="translate({x} {y}) rotate({degrees}) scale({s})">{body}</g>'

def text(t,x,y,em,c,limit=999,weight=1.6):
    advance=sum(font[ch][0] for ch in t)
    size=min(em/100,limit/advance)
    chars=''
    pos=0
    for ch in t:
        step,d=font[ch]
        if d: chars+=f'<path transform="translate({pos:.2f} 0)" d="{d}"/>'
        pos+=step
    return f'<g transform="translate({x} {y}) scale({size:.6f} {em/100:.5f})" fill="{c}" stroke="{c}" stroke-width="{weight}" stroke-linejoin="round">{chars}</g>'

def ball(x,y,r,c,ground,angle=0,multi=False):
    body=dot(0,0,32,c)
    if multi:
        body+=path('M-32 0 A32 32 0 0 1 0 -32 Q1 1 -32 0',palette['clay'])
        body+=path('M32 0 A32 32 0 0 1 0 32 Q-1 -1 32 0',palette['grass'])
    body+=path('M-32 -2 C-12 0 -1 -11 -2 -32 M2 32 C1 11 11 -1 32 2',ground,3.2)
    return group(x,y,r/32,body,angle)

def arrow(x,y,c,angle=0,scale=1):
    return group(x,y,scale,path('M-24 0 L1 -13 L-4 -3 L23 -3 V3 H-4 L1 13Z',c),angle)

def bounce(W,c,ground,flip=False):
    # The double jump on Enter, the single jump on the alternate modifiers.
    if W>230 and ground==palette['aqua']:
        d=path('M8 95H214 M22 81 Q58 76 76 89 M22 53 Q54 54 73 79 M78 83 Q105 -21 136 79 H145 Q193 -10 224 14 M94 84 L102 63 M166 83 L183 65',c,4.5)
        return group((W-262)*.5,0,1,d+ball(244,43,17,c,ground,-45))
    if W<150:
        d=path('M9 91H113 M27 43 Q58 42 74 89 M80 84 Q91 18 117 16 M90 84 L110 66',c,4.6)+ball(133,30,14,c,ground,-45)
        return f'<g transform="translate({W if flip else 0} 0) scale({-W/154 if flip else W/154} 1)">{d}</g>'
    if W>230:
        d=path('M20 91H112 M150 91H203 M38 78 Q56 45 75 78 H81 Q120 2 162 77 H169 Q181 7 228 29 M187 80 Q193 48 215 48',c,5)
        d+=ball(245,46,21,c,ground)
        return group((W-286)*.5,1,1,d)
    d=path('M4 85H66 M92 85H130 M20 74 Q63 73 74 89 M43 84 Q62 -11 97 67 M104 71 L126 44 M120 74 L133 59',c,4)
    d+=ball(138,25,13,c,ground)
    return f'<g transform="translate({W if flip else 0} 0) scale({-W/154 if flip else W/154} 1)">{d}</g>'

def score(score,c,bg):
    # Split score cards, frame posts and feet.
    d=path('M21 69H79 M35 69V87 M65 69V87 M21 88H79 M50 16V70',c,4)
    for i,digit in enumerate(score):
        x=14+i*38
        d+=path(f'M{x} 22h34v42h-34Z',c)
        d+=text(digit,x+5,56,37,bg,24,4)
    return d
def add(ident,x,y,row,col='ivory',label=None,w=1,h=1,section='base',shape='standard',style='',ink=None,ang=0):
    W,H=100+pitch*(w-1),115+pitch*(h-1)
    base=palette[col]
    c=ink or (yellow if col in ('court','aqua') else blue if col in ('ivory','ice') else white)
    label=ident if label is None else label
    if style=='jump':body=bounce(W,c,base,ang==180)
    elif style=='blank':body=''
    elif style=='score':body=score(label,c,base)
    elif style=='ball':body=ball(W/2,56,33,c,base,ang,ident=='Tricolour')
    elif style=='arrow':body=arrow(30,32,c,ang,.94)
    elif style=='court':
        body=path('M59 14H155V248H59Z M70 14V248 M144 14V248 M70 69H144 M70 191H144 M107 69V191 M53 130H161',c,3.4)
    elif style=='dual':
        body=text(label[0],14,41,34,c,56,3)+text(label[1],14,87,35,c,56,3)
    elif style=='symbol':
        if label=='-':body=path('M11 59H41',c,5)
        elif label=='x':body=path('M12 48L33 69 M33 48L12 69',c,5)
        elif label=='+':body=path('M14 130H41 M27.5 116V144',c,5)
        else:body=path('M10 58H39',c,5)+dot(24,45,3.7,c)+dot(24,71,3.7,c)
    elif style=='large':body=text(label,14,53,43,c,73,3.4)
    elif style=='two':body=''.join(text(s,9,56+26*i,26,c,W-14,1.8)for i,s in enumerate(label.split()))
    elif style=='enter':body=text('Enter',9,129,26,c,77,2)+arrow(33,156,c,0,.91)+path('M54 156H71V140',c,4.3)
    elif style=='shift':body=path('M31 31L54 54H41V76H22V54H10Z',c,3.5)+text('Shift',62,70,26,c,W-67,2)
    elif style=='tab':body=arrow(38,27,c,180,.73)+arrow(38,81,c,0,.73)+path('M56 18V35 M19 73V89',c,3)+text('Tab',19,63,24,c,52,2)
    elif style=='back':body=arrow(37,57,c,0,.98)+text(label,66,66,26,c,W-71,2)
    else:body=text(label,13,66,27,c,W-22,1.8)
    k=dict(id=ident,section=section,row=row,x=x,y=y,w=w,h=h,shape=shape,color=col,label=label or 'Space')
    if body:
        k['art']='art/'+ident+'.svg'
        (art/(ident+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.3f} {H:.3f}">{body}</svg>',encoding='utf8')
    keys.append(k)

add('Escape',0,0,4,'volt','Esc')
for i in range(12):add('F'+str(i+1),2+i+.5*(i//4),0,4,'ivory' if i//4==1 else 'court')
for i,(ident,lab) in enumerate(zip(['PrintScreen','ScrollLock','Pause'],['Print','Scroll','Pause'])):add(ident,15.5+i,0,4,label=lab)
r=1.375
for j,(lower,upper) in enumerate(zip(chr(96)+'1234567890-=','~!@#$%^&*()_+')):
    ident='Backquote' if not j else 'Minus' if j==11 else 'Equal' if j==12 else 'Digit'+lower
    add(ident,j,r,4,'court',upper+lower,style='dual')
add('Backspace',13,r,4,w=2,style='back')
add('Tab',0,r+1,3,w=1.5,style='tab')
add('CapsLock',0,r+2,2,label='Caps Lock',w=1.75)
add('ShiftLeft',0,r+3,1,label='Shift',w=2.25,style='shift')
for row,x,letters in [(3,1.5,'QWERTYUIOP'),(2,1.75,'ASDFGHJKL'),(1,2.25,'ZXCVBNM')]:
    for j,ch in enumerate(letters):add('Key'+ch,x+j,r+4-row,row,'court',ch,style='large',shape='homing' if ch in 'FJ' else 'standard')
for j,(ident,lab) in enumerate([('BracketLeft','{['),('BracketRight','}]'),('Backslash','|\\')]):
    add(ident,11.5+j,r+1,3,'ivory' if j==2 else 'court',lab,1.5 if j==2 else 1,style='dual')
for j,(ident,lab) in enumerate([('Semicolon',':;'),('Quote','"\'')]):add(ident,10.75+j,r+2,2,'court',lab,style='dual')
add('Enter',12.75,r+2,2,'volt','Enter',2.25,style='jump')
for j,(ident,lab) in enumerate([('Comma','<,'),('Period','>.'),('Slash','?/')]):add(ident,9.25+j,r+3,1,'court',lab,style='dual')
add('ShiftRight',12.25,r+3,1,label='Shift',w=2.75,style='shift')
def bottom(y,widths,suffix):
    x=0
    for key,lab,width in zip(['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight'],
                             ['Control','Super','Alt','','Alt','Super','Fn','Control'],widths):
        if not width:continue
        space=key=='Space'
        add(key+suffix,x,y,1,'court' if space else 'ivory',lab,width,section=('space' if space else 'compat') if suffix else 'base',shape='space' if space else 'standard',style='blank' if space else '')
        x+=width
bottom(r+4,[1.25]*3+[6.25]+[1.25]*4,'')
for i,key in enumerate(['Insert','Home','PageUp','Delete','End','PageDown']):
    add(key,15.5+i%3,r+i//3,4-i//3,label={'PageUp':'PgUp','PageDown':'PgDn'}.get(key,key))
for i,(code,angle) in enumerate(zip(['Up','Left','Down','Right'],[90,0,-90,180])):
    add('Arrow'+code,16.5 if not i else 14.5+i,r+3+(i>0),1,style='arrow',ang=angle)
for j,(key,lab) in enumerate(zip(['NumLock','NumpadDivide','NumpadMultiply','NumpadSubtract'],['Num Lock','/','x','-'])):
    add(key,19+j,r,4,label=lab,section='pad',style='symbol' if j else 'two')
for i,num in enumerate('789456123'):
    add('Numpad'+num,19+i%3,r+1+i//3,3-i//3,'court',num,section='pad',style='large',shape='homing' if num=='5' else 'standard')
add('NumpadAdd',22,r+1,3,label='+',h=2,section='pad',style='symbol')
add('NumpadEnter',22,r+3,1,label='Enter',h=2,section='pad',style='enter')
add('Numpad0',19,r+4,1,'court','0',2,section='pad',style='large')
add('NumpadDecimal',21,r+4,1,'court','.',section='pad',style='large')
assert len(keys)==104


add('GlassSpace625',3.75,r+5,1,'glasslime','',6.25,shape='space',section='space',style='blank')
a=r+6.1
add('EscapeIvory',0,a,4,label='Esc',section='compat')
for i,(id,col) in enumerate(zip(['Tricolour','ClayBall','GrassBall','HardBall'],['ivory','clay','grass','court'])):
    add(id,1+i,a,4,col,'Tennis',section='novel',style='ball',ink=blue if not i else white)
for i,lab in enumerate(['00','15','30','40']):
    add('Ice'+lab,9+i,a,4,'ice',lab,section='novel',style='score',ink='#4bc0fc')
    add('Aqua'+lab,17.5+i,a,4,'aqua',lab,section='novel',style='score')
    for j,col in enumerate(['ivory','volt']):
        add(col.title()+lab,15.5+j,a+i,4-i,col,lab,section='novel',style='score')
    add('WaterBall'+str(i),21.5 if not i else 17.5,a+i,4-i,'aqua','Tennis',section='novel',style='ball',ang=-i*45)
for j,col in enumerate(['ice','glasslime']):
    add('Tennis'+str(j),13+j,a,4,col,'Tennis',section='novel',style='ball',ink=white if j else '#4bbafb')
add('CourtISO',13.5,a+1,3,label='Court',w=1.5,h=2,section='compat',shape='iso',style='court')
add('Stepped',0,a+2,2,label='Caps Lock',w=1.75,section='compat',shape='stepped',style='two')
add('HashUK',10.5,a+2,2,'court','~#',section='compat',style='dual')
add('WhiteEnter',11.5,a+2,2,label='Enter',w=2.25,section='compat',style='jump')
add('AquaEnter',18.5,a+2,2,'aqua','Enter',2.25,section='novel',style='jump')
add('Shift125',0,a+3,1,w=1.25,label='Shift',section='compat',style='shift')
for j,(id,lab) in enumerate([('PipeUK','|\\'),('SpareO','O'),('SpareB','B')]):
    add(id,1.25+j,a+3,1,'court',lab,section='compat',style='dual' if not j else 'large')
add('Shift175',12.25,a+3,1,w=1.75,label='Shift',section='compat',style='shift')
add('Fn1',14,a+3,1,label='Fn',section='compat')
bottom(a+4,[1.5,1,1.5,7,1.5,1,0,1.5],'WKL')
for j in range(2):add('BlueBall'+str(j),15.5+j,a+4,1,label='Ball',section='novel',style='ball',ang=j*90)
for j,(code,angle) in enumerate(zip(['Up','Left','Down','Right'],[90,0,-90,180])):
    add('Volt'+code,18.5 if not j else 16.5+j,a+3+(j>0),1,'volt',code,section='novel',style='arrow',ang=angle)
    add('Aqua'+code,5+j,a+6,1,'aqua',code,section='novel',style='arrow',ang=angle)
x=0
for i,(w,col) in enumerate(zip([1.5,1,1.5,7,1.5,1,1.5],['ivory','clay','volt','glasslime','volt','grass','ivory'])):
    special=i==3
    add('GlassSpace7' if special else 'Rally'+str(i),x,a+5,1,col,'Space' if special else 'Tennis',w,
        section='space' if special else 'novel',shape='space' if special else 'standard',
        style='blank' if special else 'ball' if w==1 else 'jump',ang=-45 if w==1 else 180 if i>3 else 0)
    x+=w
for i in range(4):
    add('Volley'+str(i),15.5+1.25*i,a+5,1,'ivory' if i<2 else 'volt','Volley',1.25,section='novel',style='jump',ang=180*(i%2))
    add('AquaVolley'+str(i),15.5+1.5*i if i<2 else 18.5+1.25*(i-2),a+6,1,'aqua','Volley',1.5 if i<2 else 1.25,section='novel',style='jump',ang=180*(i%2))
for i,(x,w) in enumerate([(0,2.25),(2.25,2.75)]):add('SplitSpace'+str(i),x,a+6,1,'court','Space',w,section='space',shape='space',style='blank')
assert len(keys)==len({k['id'] for k in keys})==177,len(keys)
def dump(name,obj):
    (home/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
dump('kit.json',dict(id='tut-hardcourt',name='土酱硬地',artRoot='2d',palette=palette,keys=keys,
    artworkCredit='TUTKEYS × nil design · Hard court. Reconstructed vectors from supplied layout.',
    reference='originals/土酱硬地.png',materialRecipe='3d/finish.json'))
dump('presentation.json',dict(initial='all',finish='原厂高度拟合 · 哑光与透色增补',closeup=['BracketLeft','BracketRight','Enter','Quote','Semicolon','ShiftRight'],mounted={'Escape':'Tricolour','Enter':'AquaEnter','Space':'GlassSpace625',**{'Arrow'+k:'Volt'+k for k in ['Left','Up','Down','Right']}}))
dump('3d/finish.json',dict(name='Hard court • satin and transparent novelties',finish='satin-polymer',metalness=0,roughness=.475,clearcoat=.105,clearcoatRoughness=.35,grainTileMm=4.2,
    opacityByColor={k:dict(ice=.22,aqua=.48,glasslime=.42).get(k,1) for k in palette},
    transparentFinish=dict(finish='tinted-polymer',roughness=.205,clearcoat=.53,clearcoatRoughness=.125,normalScale=.11),
    normalMap='pbt-mould.png',normalScale=.43,roughnessMap='pbt-rough.png',grainProfile='satin',
    normalName='moulded-polymer-microrelief',grainProjection='oblique'))
print(Counter(k['section'] for k in keys))
