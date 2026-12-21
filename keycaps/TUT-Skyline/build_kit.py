"""TUTKEYS Skyliner. Coordinates on a nominal 100 × 115 crown. No installed fonts."""
import json
from pathlib import Path
from collections import Counter

HERE=Path(__file__).resolve().parent
ART=HERE/'2d/art'
ART.mkdir(parents=True,exist_ok=True)
PAL={'navy':'#295eac','sky':'#146cb0','cloud':'#fbfaf8'}
N,S,W='navy','sky','cloud'
INK='#103c80'
WHITE='#ffffff'
KEYS=[]
# Each outline is drawn in a 100-high em square, with the baseline at 92.
# Broad round bowls, the wave under the Q and the horizontal G are intentional.
GLYPHS={
'A':(103,'M8 96L47 8H55L95 96 M23 65H80'),
'B':(79,'M9 50H43C79 50 77 92 43 92H9V8H40C71 8 73 50 40 50'),
'C':(99,'M91 30A44 42 0 1 0 91 70'),
'D':(92,'M9 8H39C98 8 98 92 39 92H9Z'),
'E':(69,'M66 8H9V92H66 M9 49H62'),
'F':(67,'M9 100V8H65M9 49H60'),
'G':(105,'M91 30A44 42 0 1 0 97 52H51'),
'H':(88,'M9 0V100M79 0V100M9 49H79'),
'I':(19,'M9 0V100'),
'J':(71,'M62 0V64C62 98 20 101 8 77'),
'K':(85,'M9 0V100 M77 5L9 62 M42 36L79 96'),
'L':(61,'M9 0V92H60'),
'M':(109,'M9 100V9H14L54 88L95 9H100V100'),
'N':(92,'M9 100V8H13L79 92H83V0'),
'O':(105,'M97 50A44.5 42 0 1 1 8 50A44.5 42 0 1 1 97 50Z'),
'P':(77,'M9 100V8H41C78 8 78 56 41 56H9'),
'Q':(108,'M96 50A44 41 0 1 1 8 50A44 41 0 1 1 96 50Z M13 64C51 38 65 93 106 91'),
'R':(81,'M9 100V8H41C78 8 78 56 41 56H9 M39 56L76 96'),
'S':(74,'M65 27C55 -3 10 5 10 27C10 55 65 42 65 71C65 99 16 100 8 71'),
'T':(75,'M0 8H75M37 8V100'),
'U':(88,'M9 0V60C9 103 79 103 79 60V0'),
'V':(95,'M8 3L44 92H51L87 3'),
'W':(125,'M8 3L32 92H38L60 10H65L87 92H93L117 3'),
'X':(88,'M8 5L80 95 M8 95L80 5'),
'Y':(89,'M8 4L44 53L81 4 M44 53V100'),
'Z':(75,'M3 8H65L10 92H73'),
'0':(74,'M65 50Q65 92 37 92Q9 92 9 50Q9 8 37 8Q65 8 65 50Z'),
'1':(45,'M4 8H32V100'),
'2':(75,'M9 34C9 1 64 -3 64 29Q64 40 56 47L11 92H70'),
'3':(73,'M8 27C17 -4 65 6 62 28Q61 48 29 48C83 48 70 93 37 92Q13 92 8 71'),
'4':(83,'M57 100V8H52L9 70H82'),
'5':(73,'M62 8H17L12 47C44 24 68 42 64 69C61 98 21 99 8 79'),
'6':(74,'M53 5L15 48 Q9 55 9 66 A28 26 0 1 0 65 66 A28 26 0 0 0 13 52'),
'7':(72,'M4 8H62L22 97'),
'8':(74,'M37 47A23 19.5 0 1 1 37 8A23 19.5 0 1 1 37 47Z M37 47A28 22.5 0 1 1 37 92A28 22.5 0 1 1 37 47Z'),
'9':(74,'M21 95L59 52Q65 45 65 34A28 26 0 1 0 9 34A28 26 0 0 0 61 48'),
'a':(73,'M64 30V100M64 65A28 27 0 1 1 8 65A28 27 0 1 1 64 65Z'),
'c':(68,'M60 50A28 27 0 1 0 60 80'),
'e':(74,'M60 81A28 27 0 1 1 65 64H9'),
'f':(48,'M19 100V25C19 9 29 7 44 8 M4 38H43'),
'i':(18,'M9 30V100M9 2V18'),
'k':(65,'M9 0V100M57 34L10 72M32 54L60 95'),
'l':(18,'M9 0V100'),
'n':(67,'M8 100V30M8 60C8 35 58 24 58 62V100'),
'o':(74,'M65 65A28.5 27 0 1 1 8 65A28.5 27 0 1 1 65 65Z'),
'p':(73,'M9 30V127M64 65A27 27 0 1 1 10 65A27 27 0 1 1 64 65Z'),
'r':(47,'M9 100V30M9 64Q15 36 45 37'),
's':(54,'M44 50C44 33 11 34 11 48C11 66 45 57 45 78C45 97 10 97 8 77'),
't':(49,'M20 6V76Q20 94 44 92 M2 38H43'),
'u':(67,'M59 30V100M59 70C59 95 9 106 9 68V30'),
'v':(72,'M7 33L36 93L65 33'),
'x':(65,'M7 34L58 96M58 34L7 96'),
'.':(18,'M9 80V99'),
' ':(31,''),
'!':(18,'M9 0V68M9 82V100'),
'@':(110,'M70 28L63 60C59 78 88 76 95 52C104 23 78 2 51 8C-6 18 -9 110 73 91 M67 47C67 21 30 33 30 58C30 83 67 67 67 47Z'),
'#':(87,'M35 1L18 99M68 1L51 99M7 35H85M2 66H81'),
'$':(71,'M60 30C55 9 12 10 12 31C12 51 59 44 59 68C59 89 16 88 10 68M35 0V100'),
'%':(100,'M19 96L81 4M36 24A14 16 0 1 1 8 24A14 16 0 1 1 36 24 M92 76A14 16 0 1 1 64 76A14 16 0 1 1 92 76'),
'&':(88,'M73 45C47 125 -20 86 24 53C102 2 -11 -8 24 37L82 95'),
'(': (40,'M34 5Q-15 50 34 95'),
')': (40,'M6 5Q55 50 6 95'),
'?': (72,'M9 31C9 -1 66 1 62 31C60 49 32 49 32 72M32 83V100'),
'{':(43,'M41 8Q21 8 21 23V32Q21 50 3 50Q21 50 21 68V77Q21 92 41 92'),
'}':(43,'M2 8Q22 8 22 23V32Q22 50 40 50Q22 50 22 68V77Q22 92 2 92'),
'[':(44,'M43 8H10V92H43'),
']':(44,'M1 8H34V92H1'),
}
def fill(d,c=INK):return f'<path d="{d}" fill="{c}" fill-rule="evenodd"/>'
def line(d,c=INK,width=5):return f'<path d="{d}" fill="none" stroke="{c}" stroke-linejoin="round" stroke-linecap="round" stroke-width="{width}"/>'
def dot(x,y,r,c=INK):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def box(x,y,w,h,r,c=INK):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def group(content,t):return f'<g transform="{t}">{content}</g>'
def word(label,x,y,height,c=INK,maxw=999,center=False,weight=16,space=15,fit=False):
    off=0
    lines=''
    for ch in label:
        width,d=GLYPHS[ch]
        if d:lines+=f'<path d="{d}" transform="translate({off} 0)"/>'
        off+=width+space
    sy=height/100
    sx=maxw/(off-space)
    if not fit:sx=min(sx,sy)
    if center:x-=(off-space)*sx/2
    return f'<g transform="translate({x:.3f} {y}) scale({sx:.6f} {sy:.6f})" stroke="{c}" stroke-width="{weight}" stroke-linejoin="round" fill="none">{lines}</g>'
def pair(two,c):
    def mark(ch,y):
        custom={
          '~':'M11 0Q15 -6 21 -2T31 0',chr(96):'M12 -3L22 3',
          '^':'M10 5L20 -7L30 5','*':'M21 -10V10M11 -5L31 5M11 5L31 -5',
          '_':'M10 0H36','-':'M10 0H30','+':'M10 0H29M19 -9V9','=':'M10 -5H29M10 5H29',
          '|':'M15 -16V16',chr(92):'M13 -13L22 13','/':'M24 -14L13 14',
          '<':'M30 -8L11 0L30 8','>':'M11 -8L30 0L11 8',
          ',':'M18 -4L13 4',chr(39):'M18 -4L13 4','"':'M18 -4L13 4M28 -4L23 4'}
        if ch in custom:return group(line(custom[ch],c,5.7),f'translate(0 {y})')
        if ch=='.':return dot(14,y,3.5,c)
        if ch in ':;':return dot(16,y-8,3.6,c)+(dot(16,y+8,3.6,c) if ch==':' else line(f'M18 {y+6}l-5 8',c,5.4))
        h=34 if ch in '[]{}' else 28
        return word(ch,10,y-h/2,h,c,31,weight=13 if ch in '@%' else 17)
    return mark(two[0],31)+mark(two[1],79)

def badge(text,c):
    if text in ('FMS','CDU'):
        border='<rect x="14" y="39" width="72" height="37" rx="9" fill="none" stroke="'+c+'" stroke-width="5"/>'
        return border+word(text,50,48,19,c,61,True)
    return word(text,50,48,19,c,93,True)
def move(symbol,c):
    return {'logo':fill('M11 71L28 44H55L38 71Z M44 71L61 44H70L53 71Z',c),
      'hud':line('M30 46H20Q13 46 13 54V63Q13 70 20 70H31Q38 70 38 63',c,3.6)+line('M40 49A5 5 0 1 1 30 49A5 5 0 1 1 40 49',c,3),
      'transfer':line('M36 57A11.5 11.5 0 1 1 13 57A11.5 11.5 0 1 1 36 57',c,3.9),
      'arrival':fill('M10 64Q12 60 20 60H30L40 49H45L40 60H47L52 56H56L52 68H11Z',c),
      'departure':fill('M9 65L17 65L28 59L15 53L21 50L37 54L48 49Q57 46 55 52L20 70Z',c)}[symbol]
def special(label,c):
    if label=='Logo':return move('logo',c)
    if label=='Gust Lock':return word(label,12,47,20,c,127)
    if label=='Stepped':return word('Gust',12,38,20,c)+word('Lock',12,61,20,c)
    symbol,at={'Trans.':('transfer',44),'Transfer':('transfer',44),'Arrival':('arrival',64),'Departure':('departure',63),'HUD':('hud',47)}[label]
    return move(symbol,c)+word(label,at,47,20,c)

def icon(key):
    if key=='Aircraft':
        return fill('M16 32L23 25L50 31L71 14Q84 5 87 12Q90 18 82 28L65 45L73 77L66 85L51 60L36 74L38 89L32 94L20 77L7 69L14 64L29 66L43 47Z',WHITE)+line('M29 34L37 25 M61 62L71 53',WHITE,6)
    if key=='Airline':
        return fill('M6 77L40 36H62L51 77H38L45 49L20 77Z M61 77L73 36H86L74 77Z',WHITE)
    if key=='DreamISO':
        # The short wing crosses the top tongue, above the ISO notch.
        plane=fill('M18 34L77 50Q83 43 89 49L94 55L116 62L121 13H143L149 62L160 58V96L150 103V133C149 157 141 180 132 180C121 180 114 159 114 135V102L100 95L94 100H71V84L30 63Q18 57 18 47Z')
        return plane+word('DREAM',103,191,19,INK,109,True,space=25,fit=True)+word('SKYLINER',103,215,16,INK,109,True,space=16,fit=True)
    if key=='Belt':
        buckle=fill('M14 11L11 30L33 36L34 44H60V18H35Z M40 24H54V38H40Z')+box(44,28,6,6,1)
        buckle+=fill('M66 18V44H79L94 57L104 40L88 26V18Z M71 23H81V39H71Z')
        return group(buckle,'translate(37 -8) rotate(45) scale(.9)')+fill('M24 66H39V72L45 78L39 84L33 78L28 83Z')
    if key=='ExitSign':
        return fill('M14 91V18H84V91H75V27H26V85L33 91Z')+dot(42,36,6)+line('M28 52H37L44 44L59 44L67 56M44 45L51 57L40 80L49 90 M51 57L57 70H72',INK,6)
    if key=='NoSmoke':
        return fill('M13 68H45L57 80H13ZM66 68H78V80Z M81 68H84V80H81ZM87 68H90V80H87Z')+line('M11 27L79 95',INK,6)+line('M80 63C80 42 61 60 58 43C42 40 42 29 53 22 M61 24Q72 27 70 41Q90 41 89 62',INK,4.5)
    if key=='Escalator':
        return fill('M6 67H20L70 36H92V59H77L26 89H6ZM26 59V49Q26 43 33 43H42Q48 43 48 46ZM59 74H75L69 85H63L66 80L58 85L54 82Z')+dot(36,35,7)
    if key=='Signal':
        return dot(18,77,6)+''.join(line(f'M18 {77-r}A{r} {r} 0 0 1 {18+r} 77',INK,8.2) for r in (22,41,60))
    if key=='Luggage':
        return box(13,39,12,46,4)+box(31,39,38,46,1)+box(75,39,12,46,4)+line('M40 42V35Q40 31 44 31H56Q60 31 60 35V42',INK,6)
    if key=='AED':
        return fill('M51 66L28 45C11 27 33 13 51 27C67 13 90 27 73 45Z M54 30L44 43H50L47 54L59 40H53Z')+word('AED',50,75,18,INK,61,True,space=30,fit=True)
    if key=='Lavatory':
        return dot(32,34,10)+dot(69,34,10)+fill('M20 47H43Q51 47 47 55L37 80Q32 87 26 80L16 56Q12 47 20 47Z M82 84H56Q50 84 53 75L63 50Q70 42 75 50L86 75Q89 84 82 84Z')
    raise ValueError(key)

def add(id,row,x,y,color,label=None,w=1,h=1,shape='standard',sec='base',style='word'):
    label=id if label is None else label
    c=INK if color==W else WHITE
    width=100+151.19*(w-1)
    height=115+151.19*(h-1)
    if style=='word': art=word(label,11,46,20,c,width-20)
    elif style=='mark': art=special(label,c)
    elif style=='pair': art=pair(label,c)
    elif style=='badge': art=badge(label,c)
    elif style=='space':art=''
    elif style=='large':art=word(label,11,10,36,c,54,weight=16)
    elif style=='function':art=word(label,10,45,25,c,80,weight=18)
    elif style=='arrow':
        angle={'Up':-90,'Down':90,'Left':180,'Right':0}[label]
        art=group(fill('M-13 -13L16 0L-13 13L-7 0Z',c),f'translate(38 31) rotate({angle})')
    elif style=='icon':art=icon(id)
    elif style=='math':
        art={'÷':line('M13 58H38',c,5)+dot(25.5,46,3.8)+dot(25.5,70,3.8),
             '×':line('M12 48L33 69M12 69L33 48',c,5.5),
             '−':line('M11 58H32',c,5),
             '+':line('M11 133H30M20.5 123V142',c,5),
             '.':dot(15,26,4,c)}[label]
    elif style=='vertical':art=''.join(word(ch,50,60+32*i,20,c,24,True) for i,ch in enumerate(label))
    elif style=='logo':art=word(label,width/2,42,29,c,width-27,True,space=28)
    elif style=='land':art=move('arrival',c)
    else:raise ValueError(style)
    path=None
    if art:
        path='art/'+id+'.svg'
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.3f} {height:.3f}" width="{width:.3f}" height="{height:.3f}">{art}</svg>\n'
        (HERE/'2d'/path).write_text(svg,'utf8')
    KEYS.append(dict(id=id,row=row,x=x,y=y,w=w,h=h,section=sec,color=color,label=label,shape=shape,art=path,material='PBT',process='dye-sublimation'))
    return x+w

def alphas():
    add('Escape',4,0,0,N,'Exit')
    for i in range(12):
        add('F'+str(i+1),4,2+i+.5*(i//4),0,N if i<4 else S if i<6 else W,style='function')
    for i,(key,name) in enumerate(zip(['PrintScreen','ScrollLock','Pause'],['AVOD','SPOILER','HOLD'])):
        add(key,4,15.5+i,0,W,name,style='badge')
    y=1.375
    for i,(up,lo) in enumerate(zip('~!@#$%^&*()_+',chr(96)+'1234567890-=')):
        name={0:'Backquote',11:'Minus',12:'Equal'}.get(i,'Digit'+lo)
        add(name,4,i,y,N if i<5 else S if i<7 else W,up+lo,style='pair')
    add('Backspace',4,13,y,W,'Arrival',2,style='mark')
    add('Tab',3,0,y+1,N,'HUD',1.5,style='mark')
    add('CapsLock',2,0,y+2,N,'Gust Lock',1.75,style='mark')
    add('Enter',2,12.75,y+2,W,'Departure',2.25,style='mark')
    add('ShiftLeft',1,0,y+3,N,'Transfer',2.25,style='mark')
    add('ShiftRight',1,12.25,y+3,W,'Transfer',2.75,style='mark')
    for j,(x,letters,punc) in enumerate([
        (1.5,'QWERTYUIOP',[('BracketLeft','{['),('BracketRight','}]'),('Backslash','|\\')]),
        (1.75,'ASDFGHJKL',[('Semicolon',':;'),('Quote','"'+chr(39))]),
        (2.25,'ZXCVBNM',[('Comma','<,'),('Period','>.'),('Slash','?/')])]):
        for i,ch in enumerate(letters):
            x=add('Key'+ch,3-j,x,y+1+j,N if i<3-j else S if i<5-j else W,ch,
                  shape='homing' if ch in 'FJ' else 'standard',style='large')
        for code,pairname in punc:
            x=add(code,3-j,x,y+1+j,W,pairname,1.5 if code=='Backslash' else 1,style='pair')
    for i,(code,name) in enumerate(zip(['Insert','Home','PageUp','Delete','End','PageDown'],['SYS','CDU','INFO','CHKL','COMM','ND'])):
        add(code,4-i//3,15.5+i%3,y+i//3,W,name,style='badge')
    for name,x,dy in [('Up',1,0),('Left',0,1),('Down',1,1),('Right',2,1)]:
        add('Arrow'+name,1,15.5+x,y+3+dy,W,name,style='arrow')
    bottom(y+4,False)
    for i,(code,name) in enumerate(zip(['NumLock','NumpadDivide','NumpadMultiply','NumpadSubtract'],['FMS','÷','×','−'])):
        add(code,4,19+i,y,W,name,sec='pad',style='badge' if not i else 'math')
    for i,num in enumerate('7894561230'):
        add('Numpad'+num,max(1,3-i//3),19+i%3,y+1+i//3,W,num,2 if num=='0' else 1,
            sec='pad',style='large',shape='homing' if num=='5' else 'standard')
    add('NumpadAdd',3,22,y+1,W,'+',h=2,sec='pad',style='math')
    add('NumpadEnter',1,22,y+3,W,'ENTER',h=2,sec='pad',style='vertical')
    add('NumpadDecimal',1,21,y+4,W,'.',sec='pad',style='math')
    assert len(KEYS)==104

def bottom(y,seven):
    x=0
    widths=[1.5,1,1.5,7,1.5,1,0,1.5] if seven else [1.25,1.25,1.25,6.25,1.25,1.25,1.25,1.25]
    codes=['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight']
    for i,(code,width) in enumerate(zip(codes,widths)):
        if not width:continue
        text=['MCP','Logo','APU','Space','APU','Logo','Fn','MCP'][i]
        style={'Logo':'mark','Space':'space'}.get(text,'word')
        x=add(code+('Tsangan' if seven else ''),1,x,y,[N,N,S,W,W,W,W,W][i],
              text,width,shape='space' if i==3 else 'standard',
              sec=('space' if i==3 else 'compat') if seven else 'base',style=style)
    assert x==15

def extras():
    y=8.375
    def ex(code,row,x,dy,color,text,width=1,style='word',shape='standard',height=1,sec='compat'):
        add(code,row,x,y+dy,color,text,width,height,shape,sec,style)
    ex('Aircraft',4,0,0,N,'Aircraft',style='icon',sec='novel')
    ex('Airline',4,1,0,N,'Airline',style='icon',sec='novel')
    ex('R4Pipe',4,13,0,W,'|\\',style='pair')
    ex('Arrival1',4,14,0,W,'Arrival',style='land')
    ex('Arrival15',3,12,1,W,'Arrival',1.5,'mark')
    ex('DreamISO',3,13.5,1,W,'DREAM SKYLINER',1.5,'icon','iso',2)
    ex('CapsStepped',2,0,2,N,'Stepped',1.75,'mark','stepped')
    KEYS[-1]['label']='Gust Lock'
    ex('Skyliner',2,9.5,2,W,'SKYLINER',2.25,'logo',sec='novel')
    ex('HashUK',2,11.75,2,W,'~#',style='pair')
    ex('R2Pipe',2,12.75,2,W,'|\\',style='pair')
    # Shift, spare Latin and ANSI/ISO split keys.
    ex('ShiftBlue2',1,0,3,N,'Transfer',2,'mark')
    ex('ShiftWhite175',1,2,3,W,'Transfer',1.75,'mark')
    ex('ShiftBlue125',1,9.75,3,N,'Trans.',1.25,'mark')
    ex('SpareB',1,11,3,W,'B',style='large')
    ex('R1Pipe',1,12,3,W,'|\\',style='pair')
    ex('AngleUK',1,13,3,N,'<>',style='pair')
    ex('Fn1',1,14,3,W,'Fn')
    bottom(y+4,True)
    for i,(color,text) in enumerate([(S,'APU'),(W,'APU'),(N,'MCP'),(W,'MCP')]):
        ex(['AltSky','AltCloud','CtrlNavy','CtrlCloud'][i],1,i,5,color,text)
    ex('Space275',1,4,5,W,'Space',2.75,'space','space',sec='space')
    ex('Space225',1,6.75,5,W,'Space',2.25,'space','space',sec='space')
    for row,keys in [
        (4,[('Delete4','CHKL'),('ND4','ND'),('End4','COMM')]),
        (3,[('PgUp3','INFO')]),
        (2,[('Info2','INFO'),('Comm2','COMM'),('PgDn2','CDU')]),
        (1,[('ND1','ND'),('Chkl1','CHKL'),('Comm1','COMM')])]:
        for i,(code,text) in enumerate(keys):ex(code,row,15.5+i,4-row,W,text,style='badge')
    for i,(code,text) in enumerate([('Belt','Seat belt'),('ExitSign','Emergency exit'),
              ('NoSmoke','No smoking'),('Escalator','Escalator'),('Signal','Signal'),
              ('Luggage','Luggage'),('AED','AED'),('Lavatory','Lavatory')]):
        ex(code,4-i//2,19+i%2,i//2,W,text,style='icon',sec='novel')

def save(filename,obj):
    (HERE/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8')

if __name__=='__main__':
    alphas()
    extras()
    # Bounding rectangles overlap only at the missing lower-left quarter-unit of ISO.
    for i,k in enumerate(KEYS):
        for b in KEYS[:i]:
            if k['id']==b['id']:raise ValueError('Duplicate '+k['id'])
            if all(min(k[a]+k[t],b[a]+b[t])>max(k[a],b[a])+.0001 for a,t in [('x','w'),('y','h')]):
                if {k['id'],b['id']}!={'DreamISO','R2Pipe'}:raise ValueError((k['id'],b['id']))
    sections=Counter(k['section'] for k in KEYS)
    print(len(KEYS),sections,sum(bool(k['art']) for k in KEYS))
    assert len(KEYS)==152
    save('kit.json',dict(id='tut-skyline',name='土酱天际线',
        artworkCredit='TUTKEYS / Skyliner. Reconstructed from 土酱天际线.png.',
        artRoot='2d',palette=PAL,material='PBT',process='dye-sublimation',
        source='originals/土酱天际线.png',keys=KEYS))
    save('presentation.json',dict(initial='all',finish='原厂高度拟合 · PBT 热升华',
        mounted={'Escape':'Aircraft','PrintScreen':'Belt','ScrollLock':'ExitSign','Enter':'Skyliner'},
        closeup=['KeyW','KeyE','KeyR','KeyT','KeyY','KeyU','KeyS','KeyD','KeyF','KeyG','KeyH']))
