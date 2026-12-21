"""TUTKEYS Admin. Run with Python on Windows. The resulting SVGs need no fonts."""
from pathlib import Path
from math import sin,cos
from press import *

K=Kit(Path(__file__).resolve().parent,'tut-admin','土酱管理员',{'coal':'#33373e','white':'#e2e5e7','steel':'#939da6','lemon':'#f1d631','grey':'#ccd2d8'},'TUTKEYS · Amamiya Collection EP.4 · ADMIN. Reconstructed from 土酱管理员.png.')
a=K.add
D,W,Y,G='#151824','#f4f5f8','#ffe72f','#b7c0c8'
co,wh,st,yl,gr='coal','white','steel','lemon','grey'

def pict(kind,c):
    d={'Esc':'M18 1 35 18 18 35 1 18Z','Ctrl':'M15 0H35V20H15Z M7 3H0V10 M0 24V33H7 M26 33H32V27',
      'Win':'M1 2H13V13H1Z M22 2H33V13H22Z M1 22H13V33H1Z M22 22H33V33H22Z',
      'Alt':'M0 0H6 M0 0V7 M12 12H34V34H12Z M22 0H28V7 M0 23V29H6',
      'Menu':'M1 12H28V34H1Z M8 7H33V28 M14 2H37V23 M7 20H21 M7 26H21',
      'fn':'M1 1H33V33H1Z M18 33V12H24 M13 21H21','Tab':'M14 3H48L40 0 M48 3L40 10 M32 21H0L8 14 M0 21L8 27',
      'Shift':'M0 0H65 M16 36V8L6 18 M16 8L25 18','Caps Lock':'M0 0H20V20H0Z M8 15V6 M12 6V15 M32 1H52V21H32Z M37 15L47 6',
      'Backspace':'M0 0V31 M12 16H66 M23 5L12 16 23 27','Enter':'M34 1H20V18H1V3 M1 18L16 4 M1 18L15 30',
      'Print':'M8 0H0V10 M26 0H34V10 M34 26V34H26 M0 26V34H8 M11 17H23 M17 11V23',
      'Scroll':'M4 16H30 M17 3L11 10H23Z M17 31L11 24H23Z','Pause':'M10 3V31 M23 3V31',
      'Exit':'M15 0H0V32H15 M9 16H32L24 8 M32 16L24 24','Delete':'M1 1H32V18H1Z M1 1L32 18 M32 1L1 18 M3 32L12 23 M12 32L3 23',
      'Num':'M17 0L33 17 17 33 1 17Z','Insert':'M17 1V24L7 14 M17 24L27 14 M2 32H32',
      'END':'M17 1V24L7 14 M17 24L27 14 M2 32H32','Home':'M17 32V9L7 19 M17 9L27 19 M2 1H32',
      'Pgup':'M17 32V3L7 13 M17 3L27 13','Pgdn':'M17 2V31L7 21 M17 31L27 21',
      'Plus':'M1 17H33 M17 1V33','Over':'M1 17H33 M17 6V7 M17 27V28','Times':'M3 3L31 31 M31 3L3 31','Minus':'M1 17H33'}
    return (p if kind=='Win' else l)(d[kind],c)

def mod(t,color=co,flag=False):
    m=D if color==yl else W if color==st else G
    ink=Y if color==co and t in ['Win','Menu','END','Esc','Enter'] else m
    return lambda w,h:g(pict(t,m),f'translate(12 {h-97})')+txt(t,11,h-43,24,ink,w-(42 if flag else 15),color==yl)+(g(p('M0 17L17 0V17Z',Y),f'translate({w-24} {h-34})') if flag else '')
def pair(up,lo):
    return txt(up,12,23,28,D,33)+txt(lo,12,72,25,D,41,True)
def stripe(up,lo):
    def sym(t,x):
        high={'_':3, '-':3, '=':12, '.':6, ',':11, '"':10, chr(39):10, ':':18, ';':23}.get(t,25)
        offset={'.':22, ',':22, '"':0, chr(39):0, '_':23}.get(t,(28-high)/2)
        return txt(t,x,27+offset,high,W,21)
    return lambda w,h:sym(up,14)+sym(lo,59)+box(9,87,w-33,10,Y)+g(p('M0 10L10 0V10Z',D),f'translate({w-18} 87)')
def op(c):
    return txt('// OPERATOR',14,74,23,c,224,True)+l('M212 75H228V91H212Z M216 79L224 87 M224 79L216 87',c,2)
def main():
    a('Escape',4,0,0,co,mod('Esc'))
    for i in range(12):
        t='F'+str(i+1)
        a(t,4,2+i+(i//4)*.5,0,[st,wh,co][i//4],txt(t,8,76,25,[W,D,G][i//4],81,i//4==1))
    for i,t in enumerate(['Print','Scroll','Pause']):
        a(['PrintScreen','ScrollLock','Pause'][i],4,15.5+i,0,co,mod(t))
    for i,(code,up,lo) in enumerate(pairs):
        a(code,4,i,1.25,co if i==0 else st if i>10 else wh,stripe(up,lo) if i>10 else pair(up,lo) if i else txt(up,9,25,10,G)+txt(lo,9,74,10,G),label=up+' '+lo)
    for j,(chars,x) in enumerate(letters):
        for t in chars:x=a('Key'+t,3-j,x,2.25+j,wh,txt(t,13,57,39,D,65,True),shape='homing' if t in 'FJ' else 'standard',label=t)
    for code,x,y,w,t,c in [('Backspace',13,1,2,'Backspace',co),('Tab',0,2,1.5,'Tab',co),('CapsLock',0,3,1.75,'Caps Lock',co),('Enter',12.75,3,2.25,'Enter',yl),('ShiftLeft',0,4,2.25,'Shift',co),('ShiftRight',12.25,4,2.75,'Shift',co)]:
        a(code,max(1,5-y),x,y+.25,c,mod(t,c,c==co),w)
    for code,x,y,t in [('BracketLeft',11.5,2,'{['),('BracketRight',12.5,2,'}]'),('Semicolon',10.75,3,':;'),('Quote',11.75,3,'"'+chr(39)),('Comma',9.25,4,'<,'),('Period',10.25,4,'>.'),('Slash',11.25,4,'?/')]:
        a(code,5-y,x,y+.25,st,stripe(*t),label=t)
    a('Backslash',3,13.5,2.25,co,txt('|  \\',10,26,32,G)+p('M142 96L159 79V96Z',Y),1.5)
    for i,code in enumerate(nav):
        t=['Insert','Home','Pgup','Delete','END','Pgdn'][i]
        a(code,4-i//3,15.5+i%3,1.25+i//3,co,mod(t))
    mods=['ControlLeft','MetaLeft','AltLeft','Space','AltRight','ContextMenu','Fn','ControlRight']
    for y,items in [(5.25,[(i,6.25 if i==3 else 1.25) for i in range(8)]),(12.45,tsangan)]:
        x=0
        for i,w in items:
            word=['Ctrl','Win','Alt',None,'Alt','Menu','fn','Ctrl'][i]
            x=a(mods[i]+('' if y==5.25 else 'Tsangan'),1,x,y,co if word else gr,mod(word,co,True) if word else op(D),w,shape='standard' if word else 'space',sec='base' if y==5.25 else 'compat')
    for d,x,y in arrows:
        for tag,v,c,ink,sec in [('',4.25,yl,D,'base'),('Black',12.45,co,Y,'compat')]:
            a('Arrow'+d+tag,1,x+15.5,v+y,c,arrow(33,85,d,ink,'tri'),sec=sec)
    for i,code in enumerate(pad):
        t=['Num','Over','Times','Minus'][i]
        a(code,4,20+i,1.25,co,mod(t),sec='pad')
    for j,digits in enumerate(['789','456','123','0.']):
        for i,t in enumerate(digits):
            a('Numpad'+('Decimal' if t=='.' else t),max(1,3-j),20+(2 if t=='.' else i),2.25+j,wh,txt(t,9,56 if t!='.' else 90,43 if t!='.' else 10,D,56,True),2 if t=='0' else 1,sec='pad')
    a('NumpadAdd',3,23,2.25,st,mod('Plus',st),1,2,sec='pad')
    a('NumpadEnter',1,23,4.25,yl,mod('Enter',yl),1,2,sec='pad')
    a('Numpad0Extra',1,24,5.25,wh,txt('0',9,55,43,D,50,True),sec='compat')

def extra():
    def add(code,r,x,y,col,body,w=1,h=1,shape='standard'):
        return a(code,r,x,y+7.45,col,body,w,h,shape,'compat')
    add('Exit',4,0,0,yl,mod('Exit',yl))
    for i,(t,r) in enumerate([('END',4),('Delete',4),('Pgup',3),('Pgup',2),('Pgdn',2),('Pgdn',1),('END',1)]):
        add(t+str(r),r,(15.5 if i in [0,2,3,5] else 16.5),5-r,co,mod(t))
    for r,x,w in [(3,12,1.5),(2,10.25,1),(1,14,1)]:add('Pipe'+str(r),r,x,5-r,st,stripe('|','\\'),w)
    clip=l('M58 51L138 131C167 161 210 116 182 89L105 12C77 -15 34 22 59 48L136 125C153 141 172 120 158 106L88 36',G,6)
    iso=clip+g(txt('UNIT 7',0,0,14,G,89), 'translate(86 174) rotate(90)')+l('M128 228L164 192 M147 246L167 226',G,12)+p('M152 251L171 232V251Z',Y)
    add('ISOEnter',3,13.5,2,co,iso,1.5,2,'iso')
    add('CapsStepped',2,0,3,co,lambda w,h:mod('Caps Lock',co,True)(136,h),1.75,1,'stepped')
    add('EnterBlack',2,11.25,3,co,mod('Enter',co,True),2.25)
    for w,x in [(2,0),(1.75,2),(1.25,3.75)]:add('Shift'+str(w).replace('.','p'),1,x,4,co,mod('Shift',co,True),w)
    add('BExtra',1,13,4,wh,txt('B',8,57,43,D,60,True))
    for i,t in enumerate(['Alt','fn','Ctrl']):add('One'+t,1,12+i,6,co,mod(t,co,True))
    x=4
    for i,w in enumerate([2.25,2.75,3]):
        x=a('Split'+str(i),1,x,13.45,gr,op(D) if i==0 else None,w,shape='space',sec='space')

def themes():
    def n(code,row,x,y,pic,w=1,h=1,col=co,shape='standard'):
        a(code,row,x+19.6,y+7.58,col,pic,w,h,shape,'novel')
        return x+w
    bolt=p('M51 34L32 64H49L44 83L68 53H51Z',D)
    n('Triad',4,0,0,p('M13 22H43L28 48Z M57 22H87L72 48Z M36 57H66L51 82Z',Y))
    for x,s in [(1,'闇'),(3,'組')]:
        n('Flag'+str(x),4,x,0,box(36,0,28,12,Y)+l('M14 23H86V97H14Z',G)+txt(s,50,34,49,G,55,True,True))
    bird=p('M7 51L28 30H72L93 51 74 43 50 63 25 43Z',G)+l('M8 60Q15 93 39 82 M92 60Q85 93 61 82',G,5)+p('M36 73L50 64 64 73 50 82Z',Y)+circle(29,63,6,G)+circle(71,63,6,G)
    n('Bird',4,2,0,bird)
    bars=''.join(box(x,29,w,8,c) for (x,w,c) in [(10,85,'#88dfe5'),(98,39,'#e55284'),(141,36,Y),(180,43,'#baa84c')])
    n('Industries',4,4,0,bars+txt('PENGUIN',11,55,14,G,142,True)+txt('INDUSTRIES',11,74,14,G,175,True)+p('M204 91L220 75V91Z',Y),2)
    for i,s in enumerate(['Shock','Caution','Fire']):
        inner=[bolt,txt('!',44,44,30,D,15,True),p('M30 81L53 40 69 81 51 64 46 81Z',D)][i]
        n(s,3,i,1,p('M50 12L91 90H9Z',G)+inner)
    slash=l('M126 63L158 31 M135 86L161 60',G,11)+p('M149 97L166 80V97Z',Y)
    n('Kai',3,3,1,txt('改',9,25,64,G,65)+slash,1.5)
    n('RecycleText',3,4.5,1,txt('♻',6,26,61,G,53)+''.join(txt(t,64,18+i*24,16,G,101) for i,t in enumerate(['Recycle','After','Use'])),1.5)
    n('Recycle',2,0,2,txt('♻',15,18,76,G,72,True))
    adm=box(9,8,38,32,D)+txt('ENT',11,17,13,Y,33,True)+txt('ADMIN',10,54,43,D,241,True)+txt('U N I T .    2 2 5',169,10,13,D,100,True)+p('M280 56H290V66Z M280 93H290V83Z',D)
    n('AdminWide',2,1,2,adm,2.25,1,yl)
    n('AdminTall',3,6,1,g(adm,'translate(139 4) rotate(90) scale(.82 1.1)'),1.25,2,yl)
    n('Restart',2,3.25,2,g(bolt.replace(D,Y),'scale(.65)')+txt('U N I T .   2 2 5',150,15,14,G,111)+txt('〈送電再開〉',14,53,43,G,267,True),2.25)
    n('Lab',1,0,3,txt('※LAB™',10,19,26,G,148,True)+txt('AC//DC',35,63,24,G,131,True)+circle(199,53,28,G)+l('M188 42V58 M209 42V58',D,5)+p('M216 88L231 73V88Z',Y),2.25)
    beak=l('M13 42Q29 14 45 42Q29 68 13 42 M87 42Q71 14 55 42Q71 68 87 42',G,5)+p('M20 72L50 52 80 72 50 86Z',Y)
    for i in range(2):
        n('Circuit'+str(i),1,2.25+1.25*i,3,l('M12 76L50 38H73L38 76H66L104 38H126 M98 79H117',G,5)+p('M37 80L76 49 66 80Z',Y),1.25)
    hands=l('M37 22L15 70 29 79 48 56 67 76 84 69 65 22 M36 54L43 44 58 55 69 43 M34 80L47 91 66 78',G,6)
    x=4.75
    for i in range(2):x=n('Hands'+str(i),1,x,3,g(hands,'scale(1.24 1)'),1.25)
    x=0
    for i,(w,pic) in enumerate([(1.25,beak)]*2+[(1,bird)]*2+[(1.5,beak)]*2+[(1.5,hands)]*2):
        x=n('Penguin'+str(i),1,x,4,g(pic,f'translate({(w-1)*75.595} 0)'),w)
    for i,w in enumerate([6.25,7]):
        strips=''
        for j in range(19):
            pts=[(b,62+6*(j-9)+26*sin(.011*b+i)+16*cos(.029*b+j*.06)+7*cos(.036*b-i)) for b in range(200*(1-i),1050,7)]
            strips+=l('M'+' '.join(f'{x},{y:.1f}' for x,y in pts),'#abb0b5' if not j%4 else '#727880',1.05)
        n('Contour'+str(i),1,0,5+i,strips+(op(G) if not i else ''),w,1,co,'space')
    n('Power',1,0,7,g(bolt,'translate(-19 27) scale(.80)')+txt('送電再開',47,49,32,D,180,True)+txt('S T A R T    P O W E R',48,87,9,D,170,True),6.25,1,yl,'space')
    qr=''.join(box(31+x*5,44+y*5,5,5,D) for x in range(15) for y in range(15) if (x*y+7*x+3*y)%13<6)
    gift=box(16,31,372,204,'#9296ab',14)+qr+box(118,41,258,85,D,8)+txt('RE-END',137,58,46,Y,216,True)+box(28,144,348,77,D,7)+txt('MACHINES FOR A STRONGER FIELD',41,157,14,G,317,True)+txt('STATUS: ACTIVE                          E.N.D.',41,186,14,G,317,True)
    n('ReEndGift',1,0,8.25,gift,3,2)
if __name__=='__main__':
    main();extra();themes();K.finish()
