"""Rebuild TUT Taro inventories and transparent, path-only artwork."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json

HERE = Path(__file__).resolve().parent
OUT = HERE / '2d/art'
OUT.mkdir(exist_ok=True, parents=True)
GLYPHS = json.loads((HERE.parent/'Kick75-nSA/2d/glyphs.json').read_text(encoding='utf8'))
INK = '#514155'
PALETTE = dict(milk='#d5cdd7', bobaLight='#d4c5d3', bobaMid='#beaabf',
               bobaDeep='#ab8ca7', pasteLight='#d9cddf', pasteMid='#bba6bd',
               pasteDeep='#a3819e', blueberry='#8d85af', charcoal='#36343c')
SOURCES = {k: f'originals/土酱芋泥啵啵 ({n}).png' for k,n in
           [('alpha-a',1), ('alpha-b',1), ('mod',2)]}
ORIGIN = {'alpha-a':(0,0), 'alpha-b':(16,0), 'mod':(6,14.25)}
KEYS = []


def typeset(s, x, y, em, room, *, center=False):
    advance = sum(GLYPHS[c][0] for c in s)
    sx = min(em/100, room/advance)
    if center:
        x -= advance*sx/2
    out = [f'<g transform="translate({x:.2f} {y}) scale({sx:.5f} {em/100:.5f})">']
    u = 0
    for c in s:
        adv,d = GLYPHS[c]
        if d:
            out.append(f'<path transform="translate({u:.2f} 0)" d="{d}"/>')
        u += adv
    return ''.join(out)+'</g>'


def trace(d,w=0):
    stroke = f'fill="none" stroke="currentColor" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if w else ''
    return f'<path d="{d}" {stroke}/>'


def arrow(direction, x=49, y=51):
    angle={'Left':0,'Up':90,'Right':180,'Down':270}[direction]
    body = trace('M-28 0L0 -11V-2H29V2H0V11Z')
    return f'<g transform="translate({x} {y}) rotate({angle})">{body}</g>'


def draw(code, label, w, h, shape):
    if shape == 'space':
        return ''
    if len(label)==1 and label.isalpha():
        return typeset(label,7,41,47,72)
    if code.startswith('Arrow'):
        # These use the left half of the crown in the supplied kitting.
        return arrow(code[5:], 42, 50)
    if label=='Tab':
        return (trace('M9 10V30 M8 20H56 M9 89H56 M56 79V99',3.6)
                + trace('M9 20L36 8V32Z M56 89L29 77V101Z')
                + typeset('Tab',7,64,24,74))
    if label=='Shift' and w>1:
        return (trace('M6 49L26 28L47 49H37V73H16V49Z',4)
                + typeset(label,55,61,25,100+(w-1)*151-60))
    if label=='Backspace' and w==2:
        return arrow('Left',33)+typeset(label,67,62,26,173)
    if label=='Enter':
        if shape=='iso':
            return (typeset(label,107,113,25,110,center=True)
                    + trace('M134 130V158H110',4)+trace('M87 158L114 147V169Z'))
        return (trace('M95 35V53H30',4)+trace('M6 53L34 41V65Z')
                +typeset(label,105,63,26,136))
    if label=='cross':
        return trace('M34 36L66 68 M66 36L34 68',16)
    if label=='flag':
        return trace('M19 88V21H77L60 41L77 63H25V88Z')
    if label=='Soya':
        # Approximation of the circular crest, about 17 pixels on the source sheet.
        return (trace('M50 17 A35 35 0 1 1 49.99 17Z',3.25)
                + trace('M31 74L36 57L40 34L51 41L64 34L70 53L58 50L49 56L43 72L50 84 M27 77Q54 32 81 58 M44 63L58 82 M26 79L23 62L35 54',3)
                + trace('M52 45L56 45L54 49Z'))
    if label in ('Caps Lock','Back Space') and (shape=='stepped' or w==1):
        a,b = label.split()
        return typeset(a,9,45,24,87)+typeset(b,9,78,24,87)
    if len(label)==2 and not label[0].isalpha():
        return typeset(label[0],8,41,34,70)+typeset(label[1],8,90,34,70)
    return typeset(label,8,62,25,100+(w-1)*151-14)


def add(kit, code, row, x, y, label, color='milk', w=1, h=1,
        section='base', shape='standard', keycode=None):
    ident = kit+'-'+code
    assert ident not in {k['id'] for k in KEYS}
    design = draw(code,label,w,h,shape)
    art = None
    if design:
        ink = '#f8f4fb' if color=='charcoal' else INK
        width = 100+(w-1)*19.05*100/12.6
        height = 100*(14.5+19.05*(h-1))/12.6
        path = OUT/(ident+'.svg')
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.4f} {height:.4f}" width="{width:.4f}" height="{height:.4f}" fill="{ink}" color="{ink}">{design}</svg>\n',encoding='utf8')
        art = 'art/'+path.name
    ox,oy=ORIGIN[kit]
    KEYS.append(dict(id=ident,subkit=kit,source=SOURCES[kit],code=keycode or code,
                     section=section,row=row,x=x+ox,y=y+oy,w=w,h=h,shape=shape,
                     color=color,art=art,label=label))


def alpha(kit):
    is_b = kit=='alpha-b'
    lo,mid,hi = ('pasteLight','pasteMid','pasteDeep') if is_b else ('bobaLight','bobaMid','bobaDeep')
    for i in range(12):
        f = f'F{i+1}'
        tone = mid if 4<=i<=7 else hi
        add(kit,f,4,2+i+.5*(i//4),0,f,tone if is_b else lo)
    numbers = [('Backquote','~' + chr(96))]+[('Digit'+n,s+n) for n,s in zip('1234567890','!@#$%^&*()')]+[('Minus','_-'),('Equal','+=')]
    for i,(key,chars) in enumerate(numbers):
        tone = [lo,lo,mid,mid,hi,hi,lo,lo,lo,hi,hi,mid,mid][i]
        add(kit,key,4,i,1.5,chars,tone if is_b else lo)
    add(kit,'Tab',3,0,2.5,'Tab',lo,w=1.5)
    for row,letters,x,y,level,accents,pairs in [
        (3,'QWERTYUIOP',1.5,2.5,lo,[mid,mid,hi,'blueberry',lo,lo,lo,lo,'blueberry',hi,mid,mid,lo],
            [('BracketLeft','{['), ('BracketRight','}]'), ('Backslash','|\\')]),
        (2,'ASDFGHJKL',1.75,3.5,mid,[mid,hi,hi,lo,lo,lo,lo,lo,hi,hi,mid],
            [('Semicolon',':;'), ('Quote','"\'')]),
        (1,'ZXCVBNM',2.25,4.5,hi,[hi,hi,lo,lo,lo,lo,lo,lo,hi,hi],
            [('Comma','<,'),('Period','>.'),('Slash','?/')])]:
        for i,(code,label) in enumerate([('Key'+c,c) for c in letters]+pairs):
            add(kit,code,row,x+i,y,label,accents[i] if is_b else level,
                w=1.5 if code=='Backslash' else 1,shape='homing' if label in ('F','J') else 'standard')
    for code,x,y,width in [('Space',3.75,5.5,6.25),('Space7',4,6.5,7),('Space2',0,12.25,2),
                             ('Space225',2,12.25,2.25),('Space275',4.25,12.25,2.75)]:
        add(kit,code,1,x,y,f'{width}u',lo if is_b else hi,w=width,
            section='base' if code=='Space' else 'space',shape='space',keycode='Space')
    for i,c in enumerate([hi,mid]):
        add(kit,'Cross'+str(i+1),4,i,8.25,'cross',c,section='novel')
    add(kit,'F13',4,14,8.25,'F13',hi if is_b else 'milk',section='compat')
    if is_b:
        add(kit,'Flag',4,2,8.25,'flag','blueberry',section='novel')
        for i,k in enumerate('RORO'):
            add(kit,'Key'+k+('Taro' if i<2 else 'Black'),3,i,9.25,k,
                hi if i<2 else 'charcoal',section='compat',keycode='Key'+k)
    for code,x,y in [('F',4.75,10.25),('J',7.75,10.25),('B',6.25,11.25)]:
        add(kit,'Key'+code+'Extra',1 if code=='B' else 2,x,y,code,
            lo if is_b else (hi if code=='B' else mid),section='compat',keycode='Key'+code)
    for i,direction in enumerate(['Up','Left','Down','Right']):
        add(kit,'Arrow'+direction,1,i,11.25,direction,mid if is_b else hi,section='compat')


def mods():
    def m(*args,**kwargs):
        add('mod',*args,**kwargs)
    def c(*args,**kwargs):
        m(*args,section='compat',**kwargs)
    m('Escape',4,0,0,'Esc')
    for i,(code,label) in enumerate([('PrintScreen','Print'),('ScrollLock','Scroll'),('Pause','Pause'),
                                    ('Insert','Insert'),('Home','Home'),('PageUp','Pg Up'),
                                    ('Delete','Delete'),('End','End'),('PageDown','Pg Dn')]):
        m(code,3 if i>=6 else 4,15.5+i%3,[0,1.5,2.5][i//3],label)
    m('Backspace',4,13,1.5,'Backspace',w=2)
    m('CapsLock',2,0,3.5,'Caps Lock',w=1.75)
    m('Enter',2,12.75,3.5,'Enter',w=2.25)
    m('ShiftLeft',1,0,4.5,'Shift',w=2.25)
    m('ShiftRight',1,12.25,4.5,'Shift',w=2.75)
    for direction,x,y in [('Left',15.5,5.5),('Up',16.5,4.5),('Down',16.5,5.5),('Right',17.5,5.5)]:
        m('Arrow'+direction,1,x,y,direction)
    bottom = [('ControlLeft','Control'),('MetaLeft','Code'),('AltLeft','Alt'),
              ('AltRight','Alt'),('MetaRight','Code'),('Fn','Fn'),('ControlRight','Control')]
    for (key,label),x in zip(bottom,[0,1.25,2.5,10,11.25,12.5,13.75]):
        m(key,1,x,5.5,label,w=1.25)
    for (key,label),x,w in zip(bottom[:5]+bottom[-1:],[0,1.5,2.5,11,12.5,13.5],[1.5,1,1.5,1.5,1,1.5]):
        c(key+'Tsangan',1,x,6.5,label,w=w,keycode=key)
    y=8.15
    c('BackslashTop',4,0,y,'|\\',keycode='Backslash')
    c('Backspace1',4,1,y,'Back Space',keycode='Backspace')
    m('Cross',4,2,y,'cross',section='novel')
    m('Soya',4,3,y,'Soya',section='novel')
    c('Backspace15',3,0,y+1,'Backspace',w=1.5,keycode='Backspace')
    c('EnterISO',3,13.5,y+1,'Enter',w=1.5,h=2,shape='iso',keycode='Enter')
    c('BackslashISO',2,12.75,y+2,'|\\',keycode='Backslash')
    c('CapsStepped',2,0,y+2,'Caps Lock',w=1.75,shape='stepped',keycode='CapsLock')
    c('Control175',2,1.75,y+2,'Control',w=1.75,keycode='ControlLeft')
    c('FnHome',2,3.5,y+2,'Fn',keycode='Fn')
    c('Shift125',1,0,y+3,'Shift',w=1.25,keycode='ShiftLeft')
    for i,(key,label) in enumerate([('Backslash','|\\'),('IntlBackslash','><'),('ControlRight','Ctrl'),
                                    ('AltRight','Alt'),('Fn','Fn')]):
        c(key+'1',1,1.25+i,y+3,label,keycode=key)
    for legend,x,w in [('Shift1',8,1),('Shift175',9,1.75),('Shift2',10.75,2),('Shift225',12.75,2.25)]:
        c(legend,1,x,y+3,'Shift',w=w,keycode='ShiftRight')
    for key,label,col,r in [('Delete','Delete',0,4),('End','End',1,4),('PageDown','Pg Dn',2,4),
                            ('PageUp','Pg Up',2,3),('PageUp','Pg Up',1,2),('PageDown','Pg Dn',2,2),
                            ('Delete','Delete',1,1),('PageDown','Pg Dn',2,1)]:
        c(key+'R'+str(r),r,15.5+col,y+4-r,label,keycode=key)


if __name__=='__main__':
    alpha('alpha-a')
    alpha('alpha-b')
    mods()
    count = Counter(k['subkit'] for k in KEYS)
    print(count, 'total',len(KEYS), 'SVG',sum(bool(k['art']) for k in KEYS))
    assert count=={'alpha-a':75,'alpha-b':80,'mod':60}
    kit=dict(id='tut-taro',name='土酱芋泥啵啵',artRoot='2d',palette=PALETTE,
             artworkCredit='TUTKEYS × Soya Design. Reconstructed from the supplied Taro Bobo kitting plates.',
             sources=[{'file':s,'sha256':sha256((HERE/s).read_bytes()).hexdigest()} for s in sorted(set(SOURCES.values()))],
             combinations=[['alpha-a','mod'],['alpha-b','mod']],keys=KEYS)
    (HERE/'kit.json').write_text(json.dumps(kit,ensure_ascii=False,indent=2)+'\n', encoding='utf8')
