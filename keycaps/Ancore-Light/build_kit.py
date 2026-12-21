"""Generate the editable key inventory and vector-only pad prints from the kit plate."""
import json
from pathlib import Path

from illustrations import disk, lamp_sketch, line, path, return_print, selected

HERE = Path(__file__).resolve().parent
OUT = HERE/'2d/art'
OUT.mkdir(exist_ok=True)
FONT = json.loads((HERE.parent/'Kick75-nSA/2d/glyphs.json').read_text(encoding='utf8'))
KEYS = []
IDS = set()
INK_RED = '#8a243a'
INK_LIGHT = '#fff3e6'
PALETTE = {'shell':'#e8cbd9','wine':'#912c42','slate':'#64799c','olive':'#a89c99'}
PITCH = 100*19.05/12.6
DEPTH = 100*14.5/12.6


def text(s, x, baseline, em, color, max_width=None):
    width = sum(FONT[c][0] for c in s)*em/100
    fit = min(1,max_width/width) if max_width and width else 1
    body = []
    origin = 0
    for c in s:
        advance, d = FONT[c]
        if d:
            body.append(f'<path transform="translate({origin:.2f} 0)" d="{d}"/>')
        origin += advance
    return (f'<g fill="{color}" transform="translate({x:.3f} {baseline:.3f}) '
            f'scale({em*fit/100:.5f} {em/100:.5f})">'+''.join(body)+'</g>')


def icon(symbol, color):
    # 38×24 cell. These are separate top-line glyphs on the main modifiers.
    def p(d):
        return path(d,color)
    def l(d,weight=2):
        return line(d,color,weight)
    def dot(x,y,r):
        return disk(x,y,r,color)
    if symbol=='tab':
        return l('M2 6 H32 M34 2 V10 M36 18 H6 M4 14 V22')+p('M28 3 L33 6 L28 9Z M10 15 L5 18 L10 21Z')
    if symbol=='caps':
        return p('M2 5 H11 V15 H2Z M15 5 H17 V15 H15Z M21 5 H24 V8 H21Z M28 5 H31 V8 H28Z M21 12 H24 V15 H21Z M28 12 H31 V15 H28Z')
    if symbol=='shift':
        return p('M5 12 L11 2 L17 12 H13 V17 H9 V12Z M5 21 H17 V23 H5Z')
    if symbol=='ctrl':
        return ''.join(dot(x,y,1.9) for x,y in [(4,15),(8,10),(12,5),(16,10),(20,15)])
    if symbol=='win':
        return p('M2 3 H9 V10 H2Z M13 3 H20 V10 H13Z M2 14 H9 V21 H2Z M13 14 H20 V21 H13Z')
    if symbol=='alt':
        return p('M1 7 H9 V15 H1Z')+l('M9 11 H25 M25 7 H33 V15 H25Z',2.4)
    if symbol=='fn':
        return l('M2 4 H19 M2 10 H19 M2 16 H19',2.3)
    if symbol=='back':
        return l('M3 10 H28',2)+p('M2 10 L10 6 V14Z')
    if symbol=='enter':
        return l('M35 5 V12 H3',2)+p('M1 12 L11 8 V16Z')
    if symbol=='print':
        return l('M2 10 V3 H22 V10 M8 7 L12 12 L16 7')
    if symbol=='scroll':
        return l('M2 2 L19 17 M3 17 L19 3',2)+p('M14 14 L20 14 L20 20Z M3 1 L9 2 L4 7Z')
    if symbol=='pause':
        return l('M5 2 V17 M14 2 V17',2.4)
    if symbol=='insert':
        return l('M2 14 V19 H22 V14 M12 2 V12',2.1)+p('M8 9 L12 14 L16 9Z')
    if symbol in ('home','end'):
        if symbol=='home': return l('M18 18 L4 4',2)+p('M3 3 L12 6 L6 12Z')
        return l('M3 3 L17 17',2)+p('M18 18 L9 15 L15 9Z')
    if symbol in ('pgup','pgdn'):
        a=l('M9 3 V20 M5 9 H13 M5 13 H13',1.9)+p('M9 1 L13 7 H5Z')
        return a if symbol=='pgup' else f'<g transform="translate(0 22) scale(1 -1)">{a}</g>'
    if symbol=='delete':
        return (path('M1 10 L6 4 H16 V17 H6Z '+ 'M9 8 A2.6 2.6 0 1 0 9.1 8Z',color)
                + ''.join(dot(x,y,1.2) for x,y in [(20,5),(24,5),(20,10),(25,10),(30,10),(20,15),(24,15)]))
    if symbol=='escape':
        return l('M23 3 H4 V33 H23 V28',2)+p('M10 9 H32 V27 H10Z')+path('M14 13 L23 16 L20 17 L25 22 L23 23 L18 18 L17 21Z',INK_RED)
    raise ValueError(symbol)


def arrow(direction,c):
    turn={'right':0,'down':90,'left':180,'up':270}[direction]
    return f'<g transform="translate(50 43) rotate({turn})">'+line('M-25 0 H18',c,2.8)+path('M13 -6 L27 0 L13 6Z',c)+'</g>'


def write_art(id_, w, h, kind, value, cap, shape):
    if kind=='blank': return None
    width=100+(w-1)*PITCH
    height=DEPTH+(h-1)*PITCH
    c=INK_RED if cap=='shell' else INK_LIGHT
    if kind=='alpha':
        d=text(value,7,40,42,c)
    elif kind=='pair':
        upper,lower=value
        d=text(upper,8,42,34,c)+text(lower,8,87,34,c)
    elif kind=='function':
        d=text(value,8,68,27,c)
    elif kind=='single':
        s=value
        if s=='÷':
            d=line('M15 56 H45',c,3.2)+disk(30,47,2.4,c)+disk(30,65,2.4,c)
        elif s=='×':
            d=line('M14 45 L36 66 M36 45 L14 66',c,3.4)
        elif s=='−':
            d=line('M13 55 H43',c,3.4)
        elif s=='+':
            d=line(f'M30 {height/2} H72 M51 {height/2-21} V{height/2+21}',c,3)
        elif s=='pad-enter':
            d=line(f'M62 {height*.20} V{height*.79} H35',c,3)+path(f'M27 {height*.79} l12 -6 v12Z',c)
        else: d=text(s,7,66,25,c)
    elif kind=='mod':
        symbol,s=value
        left=9
        room=width-17-(PITCH*.5 if shape=='stepped' else 0)
        d=selected(icon(symbol,c),left,9,1.23)
        d+=text(s,left,96,25,c,room)
    elif kind=='arrow':
        d=arrow(value,c)
    elif kind=='esc':
        d=selected(icon('escape',c),11,15,2.35)
    elif kind=='iso':
        d=text('Enter',width*.36,height*.49,26,c,width*.54)
        d+=selected(icon('enter',c),width*.37,height*.54,1.95)
    elif kind=='illustration':
        if value in ('return-ansi','return-iso'):
            d=return_print(width,height,value=='return-iso')
        else:
            # Hanging lamp cables start on the back lip. Other prints sit
            # within the face with the hero art aligned lower on the bottom row.
            stretch=value in ('double-horn','island','spotlight')
            sx=width/100 if stretch else min(width/100,1.14)
            sy=height/100
            dx=(width-100*sx)/2
            d=selected(lamp_sketch(value),round(dx,3),0,round(sx,5),round(sy,5))
    else: raise ValueError(kind)
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.3f}" height="{height:.3f}" '
         f'viewBox="0 0 {width:.3f} {height:.3f}">{d}</svg>\n')
    dest=OUT/(id_+'.svg')
    dest.write_text(svg,encoding='utf8')
    return 'art/'+dest.name


def add(id_, row, x,y, cap, kind='blank', value=None, *, w=1,h=1,shape='standard', section='base',label=None):
    assert id_ not in IDS and cap in PALETTE
    IDS.add(id_)
    art=write_art(id_,w,h,kind,value,cap,shape)
    KEYS.append(dict(id=id_,section=section,row=row,w=w,h=h,x=x,y=y,color=cap,
                     shape=shape,art=art,label=label or (value if isinstance(value,str) else id_)))
    return x+w


def mod(id_,row,x,y,cap,symbol,label,w=1,section='base',shape='standard'):
    return add(id_,row,x,y,cap,'mod',(symbol,label),w=w,section=section,shape=shape,label=label)


def main_set():
    add('Escape',4,0,0,'wine','esc',label='Esc')
    for n in range(1,13):
        cap={3:'slate',4:'olive',5:'wine',6:'wine',7:'wine',8:'wine'}.get(n,'shell')
        x=2+(n-1)+.5*((n-1)//4)
        add(f'F{n}',4,x,0,cap,'function',f'F{n}')
    for i,(code,col,icon_,name) in enumerate([('PrintScreen','olive','print','Print'),('ScrollLock','slate','scroll','Scroll'),('Pause','slate','pause','Pause')]):
        mod(code,4,16+i,0,col,icon_,name)
    y=1.30
    pairs=[('Backquote','~','\x60'),*[(f'Digit{n}',t,n) for n,t in zip('1234567890','!@#$%^&*()')],('Minus','_','-'),('Equal','+','=')]
    for i,(code,up,lo) in enumerate(pairs):
        add(code,4,i,y,'olive' if i==0 else 'shell','pair',(up,lo),label=up+' '+lo)
    mod('Backspace',4,13,y,'olive','back','BackSpace',2)
    x=mod('Tab',3,0,y+1,'wine','tab','Tabulator',1.5)
    for s in 'QWERTYUIOP':
        x=add('Key'+s,3,x,y+1,'shell','alpha',s)
    for code,up,lo,cap,w in [('BracketLeft','{','[','shell',1),('BracketRight','}',']','shell',1),('Backslash','|','\\','wine',1.5)]:
        x=add(code,3,x,y+1,cap,'pair',(up,lo),w=w,label=up+' '+lo)
    x=mod('CapsLock',2,0,y+2,'olive','caps','Caps Lock',1.75)
    for s in 'ASDFGHJKL':
        x=add('Key'+s,2,x,y+2,'shell','alpha',s,shape='homing' if s in 'FJ' else 'standard')
    for code,up,lo in [('Semicolon',':',';'),('Quote','"',"'")]:
        x=add(code,2,x,y+2,'shell','pair',(up,lo),label=up+' '+lo)
    mod('Enter',2,x,y+2,'wine','enter','Enter',2.25)
    x=mod('ShiftLeft',1,0,y+3,'slate','shift','Shift',2.25)
    for s in 'ZXCVBNM':
        x=add('Key'+s,1,x,y+3,'shell','alpha',s)
    for code,up,lo in [('Comma','<',','),('Period','>','.'),('Slash','?','/')]:
        x=add(code,1,x,y+3,'shell','pair',(up,lo),label=up+' '+lo)
    mod('ShiftRight',1,x,y+3,'slate','shift','Shift',2.75)
    mods=[('ControlLeft','wine','ctrl','Control'),('MetaLeft','olive','win','Win'),('AltLeft','wine','alt','Alternate'),
          ('Space','wine',None,''),('AltRight','wine','alt','Alternate'),('MetaRight','olive','win','Win'),
          ('Fn','wine','fn','Fn'),('ControlRight','wine','ctrl','Control')]
    x=0
    for code,col,s,l in mods:
        if s: x=mod(code,1,x,y+4,col,s,l,1.25)
        else: x=add(code,1,x,y+4,col,w=6.25,shape='space',label='6.25u')
    x=0
    for i,(index,w) in enumerate([(0,1.5),(1,1),(2,1.5),(3,7),(4,1.5),(6,1),(7,1.5)]):
        code,col,s,l=mods[index]
        if s: x=mod(code+'Tsangan',1,x,y+5,'olive' if code=='Fn' else col,s,l,w,section='compat')
        else: x=add('SpaceTsangan',1,x,y+5,'wine',w=w,section='compat',shape='space',label='7u')
    nav=[('Insert', 'wine','insert','Insert'),('Home','olive','home','Home'),('PageUp','olive','pgup','Pg Up'),
         ('Delete','wine','delete','Delete'),('End','wine','end','End'),('PageDown','slate','pgdn','Pg Dn')]
    for i,(code,col,s,l) in enumerate(nav):
        mod(code,4-i//3,16+i%3,y+i//3,col,s,l)
    for leg,x,dy in [('up',17,3),('left',16,4),('down',17,4),('right',18,4)]:
        add('Arrow'+leg.title(),1,x,y+dy,'wine','arrow',leg)


def number_pad():
    y=1.3
    for i,(code, cap, s) in enumerate([('NumLock','olive','Num'),('NumpadDivide','slate','÷'),('NumpadMultiply','wine','×'),('NumpadSubtract','wine','−')]):
        add(code,4,20+i,y,cap,'single',s,section='pad')
    for dy,(nums,profile) in enumerate([('789',3),('456',2),('123',1)],start=1):
        for dx,num in enumerate(nums):
            add('Numpad'+num,profile,20+dx,y+dy,'shell','alpha',num,section='pad')
    add('NumpadAdd',3,23,y+1,'olive','single','+',h=2,section='pad')
    add('NumpadEnter',1,23,y+3,'slate','single','pad-enter',h=2,section='pad')
    add('Numpad0',1,20,y+4,'shell','alpha','0',w=2,section='pad')
    add('NumpadDecimal',1,22,y+4,'shell','alpha','.',section='pad')


def alternatives():
    y=7.9
    add('LampEmblem',4,0,y,'wine','illustration','monogram',section='compat')
    for i,s in enumerate(['F3','F4']):
        add(s+'Shell',4,10+i,y,'shell','function',s,section='compat')
    for code,x,r,sy,pair in [('R4Backslash',12,4,y,('|','\\')),('R4Tilde',13,4,y,('~','\x60')),
                             ('R2Backslash',12.75,2,y+2,('|','\\'))]:
        add(code,r,x,sy,'shell','pair',pair,section='compat',label=' '.join(pair))
    mod('Back1u',4,14,y,'olive','back','Back',section='compat')
    mod('Back1p5u',3,11.5,y+1,'olive','back','Back',1.5,section='compat')
    add('ISOEnter',3,13.75,y+1,'wine','iso',h=2,w=1.5,shape='iso',section='compat',label='ISO Enter')
    for i,(code,col,s,l) in enumerate([('DeleteR4','olive','delete','Delete'),('EndR4','wine','end','End'),('PgDnR4','wine','pgdn','Pg Dn')]):
        mod(code,4,16+i,y,col,s,l,section='compat')
    mod('PgUpR3',3,16,y+1,'wine','pgup','Pg Up',section='compat')
    for i,(code,col,s,l) in enumerate([('PgUpR2','wine','pgup','Pg Up'),('PgDnR2','slate','pgdn','Pg Dn')]):
        mod(code,2,16+i,y+2,col,s,l,section='compat')
    for i,(code,col,s,l) in enumerate([('DeleteR1','wine','delete','Delete'),('PgDnR1','olive','pgdn','Pg Dn')]):
        mod(code,1,16+i,y+3,col,s,l,section='compat')
    mod('CapsStepped',2,0,y+2,'olive','caps','Caps',1.75,'compat','stepped')
    mod('Control175',2,1.75,y+2,'wine','ctrl','Control',1.75,'compat')
    add('BExtra',2,7,y+2,'shell','alpha','B',section='compat')
    add('ZeroExtra',2,8,y+2,'shell','alpha','0',section='compat')
    for x,w in [(0,2.25),(2.25,1.25),(3.5,1),(10.5,1.75),(12.25,2)]:
        mod('Shift'+str(w).replace('.','p'),1,x,y+3,'slate','shift','Shift',w,'compat')
    for i,(code,col,s,l) in enumerate([('Ctrl1u','wine','ctrl','Ctrl'),('Win1u','olive','win','Win'),('Alt1u','wine','alt','Alt')]):
        mod(code,1,7+i,y+3,col,s,l,section='compat')
    for strip, cap, widths in [(0,'wine',[2.25,2.75,3]),(1,'shell',[6.25,7])]:
        x=0
        for w in widths:
            x=add('Space'+cap.title()+str(w).replace('.','p'),1,x,12.2+1.1*strip,cap,
                  w=w,section='space',shape='space',label=f'{w:g}u')+.12


def novelties():
    y=15.15
    def key(id_,r,x,dy,cap,art,w=1,h=1):
        add('Novel'+id_,r,x,y+dy,cap,'illustration',art,w=w,h=h,
            section='novel',shape='iso' if art=='return-iso' else 'standard')
    for i,(id_,cap,art) in enumerate([('Cutout','wine','pendant-cutout'),('Block','olive','pendant-block'),
                                      ('Dome','slate','pendant-dome'),('Angle','olive','angle-lamp')]):
        key(id_,4,i,0,cap,art)
    key('DoubleHorn',4,5.60,0,'olive','double-horn',2)
    key('Island',3,0,1.15,'wine','island',1.5)
    key('Projector',3,2,1.15,'wine','projector')
    key('GlobeReader',3,3,1.15,'wine','globe-and-reader')
    key('Spotlight',3,4.65,1.15,'wine','spotlight',1.5)
    key('ISOReturn',3,6.2,1.15,'wine','return-iso',1.5,2)
    key('ProjectorSlate',2,0,2.15,'slate','projector-red')
    key('Stairs',2,1,2.15,'wine','stairs')
    key('Arm',2,2,2.15,'olive','swing-arm')
    key('Return',2,3.85,2.15,'wine','return-ansi',2.25)
    key('ArchOlive',1,0,3.3,'olive','arch-star')
    key('ArchSlate',1,1,3.3,'slate','arch-star')
    key('Door',1,2,3.3,'wine','door')
    key('DoorWide',1,3.8,3.3,'wine','door',1.25)
    key('TableShade',1,5.15,3.3,'wine','table-shade',1.25)
    for r,w,entries in [(4.45,1.25,[('Elbow','wine','elbow'),('Profile','wine','profile'),('Arch','olive','arch-star')]),
                       (5.6,1.5,[('Elbow','wine','elbow'),('Profile','wine','profile')])]:
        x=0
        for id_,cap,motif in entries:
            for suffix in ('A','B'):
                key(id_+str(w).replace('.','p')+suffix,1,x,r,cap,motif,w); x+=w+.1


if __name__=='__main__':
    main_set()
    number_pad()
    alternatives()
    novelties()
    kit=dict(id='ancore-light',artworkCredit='MONSTER Lab Design; reconstructed from supplied references.',
             name='安可拉的灯',paintRecipe='3d/model/metallic-lacquer.json',
             crownStylesheet='3d/model/legends.css',palette=PALETTE,keys=KEYS,artRoot="2d")
    (HERE/'kit.json').write_text(json.dumps(kit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(f'{len(KEYS)} caps, {sum(bool(k["art"]) for k in KEYS)} printed faces')
