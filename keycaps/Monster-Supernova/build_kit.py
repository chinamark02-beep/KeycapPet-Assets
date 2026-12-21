"""MONSTER LAB DESIGN · POWER VER.1. Crown artwork from the two supplied sheets."""
import json
from pathlib import Path
from collections import Counter
from press import Kit, glyph, g, p, l, box, circle, letters, nav, pad, arrows, tsangan

here = Path(__file__).resolve().parent
kit = Kit(here, 'monster-supernova', '怪物超新星',
          dict(cream='#d9d1ce', rose='#bf9a89', cocoa='#43261d',
               tan='#bd9477', ember='#d56846', roast='#4a2c22'),
          'MONSTER LAB DESIGN · POWER VER.1 · The First Chapter of Order. '
          'Base 01 and Color 03. Drawn from the supplied kitting sheets.')
source = ['怪物超新星 (1).png', '怪物超新星 (2).png']
kit.doc.update(process='PBT · 热升华', sources={'Base 01':source[0], 'Color 03':source[1]})
mounted = {}
dark, orange, nut = '#41271f', '#ff821d', '#56331f'


def text(s, x, y, h, c, limit=400, weight=1.4):
    d, w, z = glyph(s,'Arial',False)
    sy = h/z
    sx = min(sy,limit/w)
    brush = f'<path d="{d}" fill-rule="evenodd" fill="{c}" stroke="{c}" stroke-linejoin="round" stroke-width="{weight}"/>'
    return g(brush,f'translate({x} {y}) scale({sx:.6f} {sy:.6f})')


def dart(x,y,angle,c,scale=1):
    return g(p('M0 0L21 -9L16 -2H45V2H16L21 9Z',c),
             f'translate({x} {y}) rotate({angle}) scale({scale})')


def ret(x,y,c,scale=1):
    return g(p('M0 0L19 -8L15 -2H64V-17H68V2H15L19 8Z',c),
             f'translate({x} {y}) scale({scale})')


def symbol(word, c):
    # Icons measured within the upper 1/3 of the crown of the key.
    data = {
        'Caps':lambda:p('M12 25H37V47H12Z M22 36a3.2 3.2 0 1 1 5 0v6h-5Z',c)
                     +l('M17 21V18A7.5 7.5 0 0 1 32 18V21',c,4),
        'Tab':lambda:dart(60,18,180,c,.91)+dart(13,36,0,c,.91)+l('M63 10V26M10 28V44',c,3.5),
        'Shift':lambda:p('M23 11L13 31L21 27Q22 43 37 45L37 40Q26 38 26 27L34 31Z',c),
        'Backspace':lambda:dart(13,28,0,c),
        'Ctrl':lambda:p('M12 12H33V19L26 17L22 28L32 24L33 27V40H12Z M23 34L29 27H24Z',c)
                     +l('M31 17L43 34M37 33L43 34L44 28',c,3.8),
        'Win':lambda:p('M12 11H24V23H12Z M12 28H24V40H12Z M26 23H35V11H40V40H35V28H26Z',c),
        'Alt':lambda:p('M12 12H42V38H12Z M28 16H39V34H28Z M33 20H40V31H33Z',c),
        'Fn':lambda:l('M13 16H39M13 25H39M13 34H39',c,4),
        'Print':lambda:l('M11 19V12H45V19',c,3.3)+p('M21 23H35L28 36Z',c),
        'Scroll':lambda:p('M11 11H23L20 14L28 22L36 14L33 11H45V23L41 19L28 29L15 19L11 23Z'
                          ' M11 42V30L15 34L28 24L41 34L45 30V42H33L36 39L28 31L20 39L23 42Z',c),
        'Pause':lambda:l('M15 11V38M30 11V38',c,4.8),
        'Ins':lambda:l('M12 25V36H43V25',c,3.5)+dart(27.5,30,-90,c,.56),
        'Home':lambda:dart(14,11,45,c,.85),
        'End':lambda:dart(41,38,-135,c,.85),
        'PgUp':lambda:dart(25,10,90,c,.76)+l('M17 27H33M17 33H33',c,3.5),
        'PgDn':lambda:dart(25,43,-90,c,.76)+l('M17 26H33M17 20H33',c,3.5),
        'Del':lambda:p('M12 25L20 15H40V35H20Z M20 25L25 20H33V30H25Z',c)
                     +''.join(circle(x,y,2.2,c) for x,y in ((48,17),(48,25),(48,33),(56,17),(56,25),(56,33),(64,25))),
    }
    return data[word]()


def modifier(code, c, compact=False):
    def render(W,H):
        icon, label = {
            'CapsLock':('Caps','Caps Lock'), 'Tab':('Tab','Tabulator'),
            'Backspace':('Backspace','BackSpace'), 'Back':('Backspace','Back'),
        }.get(code, (code,code))
        if code=='Enter':
            return ret(13,62,c)+text('Enter',94,44,20,c)
        if code=='ISO':
            return ret(11,57,c,.85)+text('Enter',77,40,19,c,89)
        if code=='PadEnter':
            return text('Enter',11,108,19,c,79)+ret(16,159,c)
        if code=='BackInline':
            return dart(12,58,0,c,.86)+text('Back',64,46,21,c,102)
        if code=='ShiftIcon':
            return g(symbol('Shift',c),'translate(20 30)')
        if code in ('Esc','Num') or code.startswith('F') and code!='Fn':
            return text(code,12,48,20,c,79)
        # Keep the capital height constant even on labels with descenders.
        height=26 if any(ch in label for ch in 'gpqy') else 21
        return symbol(icon,c)+text(label,12,72,height,c,min(W-18,126 if compact else W),1.85)
    return render


def letter(ch,c,bar=False):
    shape=text(ch,12,11,38 if ch!='Q' else 40,c,56,1.35)
    return shape + (box(39,96,23,4.7,c,.6) if bar else '')


def dual(s,c):
    if s=='~•':return text('~',13,17,11,c,33,1)+circle(20,77,7,c)
    if s=='_-':return box(12,31,30,4.8,c)+box(12,82,19,4.6,c)
    if s=='+=':return l('M12 30H36M24 18V42M12 78H35M12 88H35',c,4.5)
    if s=='^6':return l('M12 33L24 18L36 33',c,4)+text('6',12,68,25,c,31,1.75)
    if s=='*8':return l('M23 16V39 M12 22L34 33 M12 33L34 22',c,3.6)+text('8',12,68,25,c,31,1.75)
    if s==':;':return circle(18,19,3.9,c)+circle(18,33,3.9,c)+circle(18,76,3.9,c)+text(',',14,88,14,c,8)
    if s=='"\'':return l('M14 13V25M27 13V25M20 87V99',c,4.8)
    if s=='|\\':return l('M16 13V25M16 39V51M14 67L34 97',c,4.6)
    if s[0] in '<>':
        return text(s[0],12,12,28,c,32)+ (circle(18,91,4,c) if s[1]=='.' else text(',',14,86,14,c,9))
    if s[0] in '{}?':return text(s[0],12,11,37,c,26)+text(s[1],12,62,35,c,26)
    return text(s[0],12,15,26,c,31,1.75)+text(s[1],12,68,25,c,31,1.75)


def arrows_ink(direction,c):
    x,y,angle={'Left':(10,30,0),'Right':(56,30,180),'Up':(31,10,90),'Down':(31,52,-90)}[direction]
    return dart(x,y,angle,c,.98)


def put(code,row,x,y,col,draw,w=1,h=1,shape='standard',part='base',label=None,alt=False):
    ident = 'C03'+code if alt else code
    nxt=kit.add(ident,row,x,y,col,draw,w,h,shape,'novel' if alt else part,label or code)
    kit.keys[-1].update(subkit='Color 03' if alt else 'Base 01',finish='PBT dye-sublimation')
    if alt and code!='EscapeIvory':
        mounted[code]=ident
    return nxt


def number_row(y,alt=False):
    col,c=('tan',nut) if alt else ('cream',dark)
    pairs=[('Backquote','~•')]+[('Digit'+digit,sign+digit) for sign,digit in zip('!@#$%^&*()','1234567890')]+[('Minus','_-'),('Equal','+=')]
    for i,(code,symbols) in enumerate(pairs):
        put(code,4,i,y,col,dual(symbols,c),label=symbols,alt=alt)
    put('Backspace',4,13,y,'tan' if alt else 'cocoa',modifier('Backspace',nut if alt else orange),2,label='BackSpace',alt=alt)


def alphas(y,alt=False):
    suffixes=[[('BracketLeft','{['),('BracketRight','}]'),('Backslash','|\\')],
              [('Semicolon',':;'),('Quote','"\'')],
              [('Comma','<,'),('Period','>.'),('Slash','?/')]]
    for j,(chars,x) in enumerate(letters[:2] if alt else letters):
        col,c=[('roast',orange),('ember',dark)][j] if alt else ('cream',dark)
        for ch in chars:
            # Base 01 explicitly shows bars. Color 03 is unmarked at the same scale.
            marked=ch in 'FJ' and not alt
            x=put('Key'+ch,3-j,x,y+j,col,letter(ch,c,marked),shape='homing' if marked else 'standard',label=ch,alt=alt)
        for code,s in suffixes[j]:
            x=put(code,3-j,x,y+j,col,dual(s,c),1.5 if code=='Backslash' else 1,label=s,alt=alt)
    put('CapsLock',2,0,y+1,'ember' if alt else 'cocoa',modifier('CapsLock',dark if alt else orange),1.75,label='Caps Lock',alt=alt)


def bottom(y,extra=False):
    widths=tsangan if extra else [(i,6.25 if i==3 else 1.25) for i in range(8)]
    codes=['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight']
    x=0
    for i,w in widths:
        word=['Ctrl','Win','Alt',None,'Alt','Win','Fn','Ctrl'][i]
        ident='Fn1' if extra and i==5 else codes[i]+('Tsangan' if extra else '')
        if ident=='Fn1':word='Fn'
        x=put(ident,1,x,y,'cocoa' if word else 'cream',modifier(word,orange) if word else None,w,
              shape='standard' if word else 'space',part='compat' if extra else 'base',label=word or 'Space')


def base():
    put('Escape',4,0,0,'rose',modifier('Esc',dark),label='Esc')
    for i in range(12):
        code='F'+str(i+1)
        special=4<=i<=7
        put(code,4,2+i+.55*(i//4),0,'cocoa' if special else 'cream',modifier(code,orange if special else dark))
    for i,(code,word) in enumerate(zip(['PrintScreen','ScrollLock','Pause'],['Print','Scroll','Pause'])):
        put(code,4,15.75+i,0,'cocoa',modifier(word,orange),label=word)
    number_row(1.35)
    alphas(2.35)
    for name,code,x,y,row,w in [('Tab','Tab',0,2.35,3,1.5),('Enter','Enter',12.75,3.35,2,2.25),
                                   ('Shift','ShiftLeft',0,4.35,1,2.25),('Shift','ShiftRight',12.25,4.35,1,2.75)]:
        put(code,row,x,y,'rose' if name=='Enter' else 'cocoa',modifier(name,dark if name=='Enter' else orange),
            w,label='Tabulator' if name=='Tab' else name)
    for i,(code,word) in enumerate(zip(nav,['Ins','Home','PgUp','Del','End','PgDn'])):
        put(code,4-i//3,15.75+i%3,1.35+i//3,'cocoa',modifier(word,orange),label=word)
    for d,x,y in arrows:put('Arrow'+d,1,15.75+x,4.35+y,'cocoa',arrows_ink(d,orange),label=d)
    bottom(5.35)
    assert len(kit.keys)==87


def numpad():
    plus=l('M12 132H50M31 113V151',orange,4.6)
    ops=[modifier('Num',orange),circle(27,41,3.4,orange)+box(12,54,30,4.6,orange)+circle(27,72,3.4,orange),
         l('M12 45L34 67M12 67L34 45',orange,4.6),box(12,54,27,4.8,orange)]
    for i,code in enumerate(pad):
        put(code,4,19.5+i,1.35,'cocoa',ops[i],part='pad',label=['Num','÷','×','−'][i])
    for j,group in enumerate(['789','456','123','0.']):
        for i,ch in enumerate(group):
            code='Numpad'+('Decimal' if ch=='.' else ch)
            put(code,max(1,3-j),19.5+(2 if ch=='.' else i),2.35+j,'cream',
                circle(17,39,4.2,dark) if ch=='.' else letter(ch,dark,ch=='5'),2 if ch=='0' else 1,
                shape='homing' if ch=='5' else 'standard',part='pad',label=ch)
    put('NumpadAdd',3,22.5,2.35,'cocoa',plus,1,2,part='pad',label='+')
    put('NumpadEnter',1,22.5,4.35,'rose',modifier('PadEnter',dark),1,2,part='pad',label='Enter')
    assert len(kit.keys)==104


def extras():
    def extra(code,row,x,y,col,body,w=1,h=1,shape='standard',label=None):
        put(code,row,x,7.35+y,col,body,w,h,shape,'compat',label)
    for i,(col,c) in enumerate([('rose',dark),('cocoa',orange)]):
        body=(
            text('Monster',11,34,15,c,78)+text('L A B',27,63,12,c,47)+l('M23 62H17V74M77 75H83V63',c,2.5))
        extra('Monster'+col.title(),4,i,0,col,body,label='Monster LAB')
    extra('Pipe4',4,13,0,'cocoa',dual('|\\',orange),label='|\\')
    extra('Back1',4,14,0,'cocoa',modifier('Back',orange),label='Back')
    extra('Back15',3,12,1,'cocoa',modifier('BackInline',orange),1.5,label='Back')
    extra('ISOEnter',3,13.5,1,'rose',modifier('ISO',dark),1.5,2,'iso','Enter')
    extra('Pipe2',2,12.5,2,'cream',dual('|\\',dark),label='|\\')
    extra('CapsStepped',2,0,2,'cocoa',modifier('Caps',orange,True),1.75,1,'stepped','Caps')
    extra('Ctrl175',2,1.75,2,'cocoa',modifier('Ctrl',orange),1.75,label='Ctrl')
    extra('Shift125',1,0,3,'cocoa',modifier('Shift',orange),1.25,label='Shift')
    extra('Shift1',1,1.25,3,'cocoa',modifier('ShiftIcon',orange),label='Shift')
    extra('BExtra',1,4.85,3,'cream',letter('B',dark),label='B')
    extra('Numpad0Extra',1,5.85,3,'cream',letter('0',dark),label='0')
    for i,word in enumerate(['Ctrl','Win','Alt']):
        extra(word+'1',1,7.65+i,3,'cocoa',modifier(word,orange),label=word)
    extra('Shift175',1,11.25,3,'cocoa',modifier('Shift',orange),1.75,label='Shift')
    extra('Shift2',1,13,3,'cocoa',modifier('Shift',orange),2,label='Shift')
    bottom(11.35,True)
    for i,(x,w) in enumerate([(0,2.25),(2.25,2.75),(5,3)]):
        put('Split'+str(i),1,x,14.2,'cream',None,w,shape='space',part='space',label='Space')
    assert len(kit.keys)==132


def color03():
    y=16.45
    put('EscapeIvory',4,0,y,'cream',modifier('Esc',dark),label='Esc',alt=True)
    put('Escape',4,1,y,'ember',modifier('Esc',dark),label='Esc',alt=True)
    for i in range(4):
        code='F'+str(5+i)
        put(code,4,6.5+i,y,'cream',modifier(code,dark),alt=True)
    number_row(y+1.3,True)
    alphas(y+2.3,True)
    for i,d in enumerate(['Up','Left','Down','Right']):
        put('Arrow'+d,1,8.8+i,y+4.55,'ember',arrows_ink(d,dark),label=d,alt=True)
    assert len(kit.keys)==181 and len(mounted)==48


if __name__=='__main__':
    for name in source:assert (here/'originals'/name).is_file()
    base()
    numpad()
    extras()
    color03()
    by={k['id']:k for k in kit.keys}
    for code,alt in mounted.items():
        assert all(by[code][f]==by[alt][f] for f in ('row','w','h'))
    assert not any('Key'+ch in mounted for ch in 'ZXCVBNM')
    assert Counter(k['color'] for k in kit.keys if k['subkit']=='Color 03')==dict(cream=5,ember=17,roast=13,tan=14)
    kit.finish()
    view=dict(initial='mounted', scopeLabels={'mounted':'Color 03 搭配','novel':'Color 03 增补'},
               finish='原厂高度拟合 · PBT 热升华',
              mounted=mounted, closeup=['C03KeyR','C03KeyT','C03KeyY','C03KeyF','C03KeyG','C03KeyH','KeyV','KeyB','KeyN'])
    (here/'presentation.json').write_text(json.dumps(view,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
