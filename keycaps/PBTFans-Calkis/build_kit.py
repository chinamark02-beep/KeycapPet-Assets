"""PBTFans / Soya Tea CALKIS. Original chart row R1 → CAD R1 → library row 4."""
import json
from pathlib import Path
from press import Kit, glyph, g, p, l, circle, box
HERE=Path(__file__).resolve().parent
load=lambda f:json.loads(f.read_text('utf-8-sig'))
PAL={'milk':'#e5e3e1','navy':'#384990','soda':'#4897ce','berry':'#ac3c44'}
MILK,NAVY,SODA,BERRY=PAL
DARK='#192e76'; BLUE='#2473ad'; WHITE='#f8f8f5'
kit=Kit(HERE,'pbtfans-calkis','可尔必思',PAL, 'PBTFans × Soya Tea · CALKIS. Reconstructed from Base and Numpad kit charts.')
kit.doc.update(material='PBT',source=['originals/可尔必思 (2).png','originals/可尔必思 (1).png'])
def text(s,x,y,h,c=DARK,mw=0,bold=False,face='Arial',mid=False):
    if not s:return ''
    d,a,b=glyph(s,face,bold)
    sy=h/b;sx=min(mw/a,sy) if mw else sy
    if mid:x-=a*sx*.5
    return g(p(d,c),f'translate({x:.3f} {y:.3f}) scale({sx:.6f} {sy:.6f})')
def kana(ch,x=57,y=68,h=30):
    return text(ch,x,y,h,BLUE,36,False,'Yu Gothic Medium')
def alpha(ch,kana1,small=''):
    d=text(ch,11,11,33,DARK,42)
    d+=kana(kana1,59,57,28) if ch in 'FJ' else kana(kana1)
    if small:d+=kana(small,66,14,21)
    return d
def pair(a,b,ka='',up=''):
    marks={'~':(8,24),'.':(7,25),'_':(4,25),'-':(4,25),'+':(20,27),'=':(14,26),'!':(24,13),'@':(26,25),';':(21,17),':':(18,18),"'":(10,16),'"':(11,22),'|':(24,16),'*':(15,22),'>':(19,26),'<':(19,26),',':(11,18),'^':(11,24)}
    def side(ch,y):
        h,w=marks.get(ch,(25,24))
        return text(ch,20,y-h/2,h,DARK,w,mid=True)
    out=side(a,26)+side(b,82)
    if ka:
        if ka=='゛':out+=l('M67 72L74 78 M76 69L83 75',BLUE,3)
        elif ka=='゜':out+=l('M80 74A6 6 0 1 1 68 74A6 6 0 1 1 80 74',BLUE,2.8)
        else:out+=kana(ka,56,67,31)
    if up:out+=kana(up,64,15,22)
    return out
def arrow(direction,x,y,c=WHITE,size=1):
    return g(p('M-24 -3.1H1L-6 -12.6L26 0L-6 12.6L1 3.1H-24Z',c),f'translate({x} {y}) rotate({dict(Right=0,Left=180,Down=90,Up=-90)[direction]}) scale({size})')
def ret(x,y,c=WHITE,short=False):
    w=41 if short else 87
    return arrow('Left',x+25,y,c,.87 if short else 1.05)+l(f'M{x+28} {y} H{x+w} V{y-20}',c,5)
def legend(s,col=NAVY,led=False):
    ink=DARK if col==MILK else WHITE
    def draw(w,h):
        width=w-16
        if s=='Tab':
            return arrow('Left',39,25,ink,1.02)+arrow('Right',39,91,ink,1.02)+l('M12 13V36 M65 79V103',ink,4)+text('Tab',12,47,22,ink,65,True)
        if s=='Shift':
            return l('M15 55L35 35L55 55H46V77H24V55Z',ink,4.5)+text('Shift',68,43,23,ink,width-54,True)
        if s=='Enter':
            return ret(17,58,ink)+text('Enter',112,44,23,ink,width-97,True)
        if s=='VerticalEnter':
            return text('Enter',w/2,h*.46-18,19.5,ink,78,True,mid=True)+ret(w/2-21,h*.46+35,ink,True)
        if s=='Backspace' and w>190:
            return arrow('Left',37,57,ink,1.04)+text(s,70,44,23,ink,width-57,True)
        if s.startswith('Arrow'):
            return arrow(s[5:],29,32,ink,1.04)
        if s.startswith('CapsStack'):
            result=text('Caps',11,31,21,ink,78,True)+text('Lock',11,59,21,ink,78,True)
        elif s=='BackStack':
            return text('Back',11,29,21,ink,75)+text('Space',11,58,21,ink,79)
        elif s=='X':
            return l('M35 42L65 72 M65 42L35 72',ink,16)
        elif s=='PBT':
            return ''.join(g(l('M16 16H45V27Q45 33 38 33H29V25 M16 39V26H22 M16 49H39Q49 49 49 39V16 M30 57V42H16',ink,4.9),f'rotate({angle} 50 57)') for angle in (0,90,180,270))
        elif s in ('÷','×','−','+','='):
            center=h/2
            horiz=box(9,center-2.4,32,4.8,ink,1)
            if s=='−':return horiz
            if s=='×':return g(horiz+box(22.6,center-16,4.8,32,ink,1),f'rotate(45 25 {center})')
            if s=='+':return horiz+box(22.6,center-16,4.8,32,ink,1)
            if s=='÷':return horiz+circle(25,center-12,3.4,ink)+circle(25,center+12,3.4,ink)
            if s=='=':return box(9,center-8,32,4,ink)+box(9,center+4,32,4,ink)
        else:
            result=text(s,10 if w<118 else 14,44,22,ink,width,not (col==MILK and s.startswith('F')))
        if led:result+=box(w*.5-12,h-18,24,18,WHITE,2)+box(w*.5-12,h-12,24,2,'#a7bac6')
        return result
    return draw
def pad(d):
    hints={'7':'Home','8':'Up','9':'Pg Up','4':'Left','6':'Right','1':'End','2':'Down','3':'Pg Dn','0':'Insert','.':'Delete'}
    base=text(d,10,10 if d!='.' else 36,34 if d!='.' else 6,DARK,29)
    hint=hints.get(d,'')
    if hint in ['Up','Left','Right','Down']:return base+arrow(hint,73,82,BLUE,.76)
    if hint:return base+text(hint,10,73,19,BLUE,82)
    return base
abc=dict(zip('QWERTYUIOPASDFGHJKLZXCVBNM','たていすかんなにらせちとしはきくまのりつさそひこみも'))
digits={'Backquote':('~','\x60','ろ'),'Minus':('_','-','ほ'),'Equal':('+','=','へ'),
'BracketLeft':('{','[','゛','「'),'BracketRight':('}',']','゜','」'),'Backslash':('|','\\','む'),
'Semicolon':(':',';','れ'),'Quote':('"',"'",'け'),'Comma':('<',',','ね','、'),'Period':('>','.','る','。'),'Slash':('?','/','め','・')}
for d,s,ka,up in zip('1234567890','!@#$%^&*()','ぬふあうえおやゆよわ','  ぁぅぇぉゃゅょを'):digits['Digit'+d]=(s,d,ka,up.strip())
labels={'Escape':'Esc','PrintScreen':'Print','ScrollLock':'Scroll','ControlLeft':'Control','ControlRight':'Control','MetaLeft':'Code','MetaRight':'Code','AltLeft':'Alt','AltRight':'Alt','CapsLock':'Caps Lock','PageUp':'Pg Up','PageDown':'Pg Dn','ShiftLeft':'Shift','ShiftRight':'Shift','NumLock':'Num','NumpadDivide':'÷','NumpadMultiply':'×','NumpadSubtract':'−','NumpadAdd':'+','NumpadEnter':'VerticalEnter'}
# Use just the library's ANSI grid and row geometry, not another design's artwork.
grid=load(HERE/'ansi.json')
for item in grid:
    if item['section'] not in ('base','pad'):continue
    name=item['id'];col=NAVY;label=labels.get(name,name)
    if name.startswith('Key'):
        ch=name[-1];ka=abc[ch];small={'E':'ぃ','Z':'っ'}.get(ch,'')
        label=ch+' '+small+ka;art=alpha(ch,ka,small);col=MILK
    elif name in digits:col=MILK;label=' '.join(digits[name]);art=pair(*digits[name])
    elif name=='Space':col=MILK;art=None
    elif name.startswith('Numpad') and (name[-1].isdigit() or name=='NumpadDecimal'):
        col=MILK;label=name[-1] if name[-1].isdigit() else '.';art=pad(label)
    else:
        if name.startswith('F') and name[1:].isdigit() and int(name[1:]) not in range(5,9):col=MILK
        if name.startswith('Shift'):col=SODA
        art=legend(label,col)
    kit.add(name,item['row'],item['x'],item['y'],col,art,item['w'],item['h'],item['shape'],item['section'],label)
def add(code,label,row,x,y,col=NAVY,w=1,h=1,shape='standard',art=None,sec='compat',led=False):
    draw=art if art is not None else legend(label,col,led)
    kit.add(code,row,x,y,col,draw,w,h,shape,sec,label)
nav=[('Delete4','Delete',4),('End4','End',4),('PgDn4','Pg Dn',4),('Insert3','Insert',3),('Home3','Home',3),('PgUp3','Pg Up',3),('End2','End',2),('PgUp2','Pg Up',2),('PgDn2','Pg Dn',2),('Delete1','Delete',1),('End1','End',1),('PgDn1','Pg Dn',1)]
for i,(code,label,row) in enumerate(nav):add(code,label,row,15.5+i%3,8.375+i//3)
add('Fn1','Fn',1,7,12.875)
# Replacement sets on the Base sheet. Keep the stepped Caps and windowed Caps distinct.
add('ScrollWindow','Scroll',4,18.5,0,led=True)
add('EscBerry','Esc',4,0,6.625,BERRY,sec='novel')
add('CrossBerry','X',4,1,6.625,BERRY,sec='novel')
add('EnterBerry','Enter',2,2.25,6.625,BERRY,w=2.25,sec='novel')
add('EnterISOBerry','VerticalEnter',3,4.75,6.625,BERRY,w=1.5,h=2,shape='iso',sec='novel')
for direction,x,y in [('Up',1,0),('Left',0,1),('Down',1,1),('Right',2,1)]:add('ArrowWhite'+direction,'Arrow'+direction,1,15.5+x,6.375+y,MILK)
x=0
for name,label,width in [('ControlLeft','Control',1.5),('MetaLeft','Code',1),('AltLeft','Alt',1.5),('Space','Space',7),('AltRight','Alt',1.5),('MetaRight','Code',1),('ControlRight','Control',1.5)]:
    blank=name=='Space'
    add(name+'Tsangan',label,1,x,14.25,MILK if blank else NAVY,width,shape='space' if blank else 'standard',sec='space' if blank else 'compat',art='' if blank else None)
    x+=width
def pipe(keyid,row,x,y,c,w=1):
    ink=DARK if c==MILK else WHITE
    def print_vertical(width,height):
        return text('|',13,14,24,ink)+text('\\',11,64,26,ink)+text('む',width-45,65,32,BLUE if c==MILK else WHITE,35,False,'Yu Gothic Medium')
    add(keyid,'| \\ む',row,x,y,c,w,art=print_vertical)
add('BackquoteNavy','~ ろ',4,0,8.875,art=text('~',11,24,9,WHITE)+text('\x60',14,69,6,WHITE)+text('ろ',54,65,32,WHITE,34,False,'Yu Gothic Medium'))
pipe('Pipe4',4,1,8.875,MILK)
add('Back1','BackStack',4,2,8.875,MILK)
add('F13','F13',4,3,8.875,MILK)
for i,c in enumerate([NAVY,SODA,MILK]):add('Cross'+c,'X',4,4+i,8.875,c,sec='novel')
add('PBTFans','PBT',4,7,8.875,MILK,sec='novel')
add('Back15','Backspace',3,0,9.875,NAVY,1.5)
pipe('PipeNavy',3,1.5,9.875,NAVY,1.5)
add('SteppedCaps','CapsStack',2,0,10.875,NAVY,1.75,shape='stepped')
add('Ctrl175','Control',2,1.75,10.875,NAVY,1.75)
add('Fn2','Fn',2,3.5,10.875)
for ch,x in [('F',5),('J',8)]:add('Spare'+ch,ch+' '+abc[ch],2,x,10.875,MILK,art=alpha(ch,abc[ch]))
add('SteppedWindow','CapsStack',2,9.375,10.875,NAVY,1.75,shape='stepped',led=True)
add('CapsWindow','Caps Lock',2,11.125,10.875,NAVY,1.75,led=True)
pipe('Pipe2',2,12.875,10.875,MILK)
add('EnterISO','VerticalEnter',3,13.875,9.875,NAVY,1.5,2,'iso')
add('Shift125','Shift',1,0,11.875,SODA,1.25)
pipe('Pipe1',1,1.25,11.875,MILK)
add('AngleUK','> <',1,2.25,11.875,MILK,art=pair('>','<'))
add('SpareB','B こ',1,6,11.875,MILK,art=alpha('B','こ'))
add('Shift1','Shift',1,8,11.875,SODA,art=text('Shift',10,45,22,WHITE,78,True))
for x,width in [(9,1.75),(10.75,2),(12.75,2.25)]:
    add('Shift'+str(int(width*100)),'Shift',1,x,11.875,SODA,width)
for x,name,label,width in [(0,'Code15Left','Code',1.5),(1.5,'Code15Right','Code',1.5),(3,'Ctrl1Left','Ctrl',1),(4,'Ctrl1Right','Ctrl',1),(5,'Alt1Left','Alt',1),(6,'Alt1Right','Alt',1),(8,'Super1','Super',1)]:
    add(name,label,1,x,12.875,NAVY,width)
# Numpad sheet, otherwise unsupported 1u / window alternatives.
add('NumpadEqual','=',4,23,1.375)
add('NumWindow','Num',4,24,1.375,led=True)
add('MinusPad1','−',3,23,2.375)
add('PlusPad1','+',2,23,3.375)
add('PadFiveNoBar','5',2,24,3.375,MILK,art=pad('5'))
add('NumpadEnterBerry','VerticalEnter',1,23,4.375,BERRY,h=2)
add('Numpad0Narrow','0 Insert',1,19,6.375,MILK,art=pad('0'))
add('Numpad00','00',1,20,6.375,MILK,art=pad('00'))

for a in kit.keys:
    a['material']='PBT'
    a['chartRow']=5-a['row']
kit.finish()
keys={a['id']:a for a in kit.keys}
layout=load(HERE.parent.parent/'keyboards/QK100MK2/3d/studio/layout.json')['keys']
mapping={}
for slot in layout:
    c=slot['code']
    cap={'End':'End4','Delete':'Delete4','PageUp':'PgUp3','PageDown':'PgDn2','Fn':'Fn1'}.get(c,c)
    row=[4,4,3,2,1,1][slot['row']]
    a=keys[cap]
    assert (a['w'],a['h'],a['row'])==(slot['u'],slot['v'],row),(slot,a)
    mapping[c]=cap
assert len(set(mapping.values()))==100
(HERE/'qk100-map.json').write_text(json.dumps(mapping,indent=2,ensure_ascii=False)+'\n','utf8')
