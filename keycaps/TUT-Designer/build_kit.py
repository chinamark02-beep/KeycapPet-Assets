"""Reproduce TUTKEYS design-tool legends and both kit layouts."""
from plate import Plate, Path, text, line, fill, circle, group, arrow, sign

COLORS={'ivory':'#f4e9e0','sand':'#dfd3bc','brick':'#ba6b5d','moss':'#345338','ochre':'#ce9151',
        'lichen':'#b8b083','steel':'#95a5b0','sage':'#798c7c','plum':'#8b718f','slate':'#707b8b',
        'cocoa':'#98796b','clay':'#d6957c'}
CREAM='#fff6e9'
RED='#b74e3d'

def palette(code):
    named=dict(Escape='brick',PrintScreen='lichen',ScrollLock='ochre',Pause='moss',Backquote='lichen',
               Digit4='steel',Digit5='clay',Digit6='slate',Digit9='cocoa',Digit0='plum',Backslash='steel',
               Semicolon='moss',Quote='ochre',Enter='brick',Comma='plum',Period='steel',Slash='sage')
    if code in named:return named[code]
    if code.startswith(('Key','Digit','Bracket')) or code in ('Equal','Minus','Space'):return 'ivory'
    if code.startswith('F') and code[1:].isdigit():
        return 'sand' if 5<=int(code[1:])<=8 else 'ivory'
    return 'sand'

SYMBOLS={
'Q':'M4 19Q-1 3 14 3Q30 4 23 20L20 24L17 17L24 18M3 14L9 17L6 22Z',
'W':'M1 7L8 1L15 8L9 15ZM11 17L17 10L25 17L19 24ZM9 11L17 17',
'E':'M4 6H24V22H4ZM3 2L11 10L7 11L10 16M15 10H21V17H15',
'R':'M4 10A10 10 0 1 1 8 22M1 3L4 11L10 5',
'T':'M3 4H23M13 4V23M9 23H17M3 4V8M23 4V8',
'Y':'M2 25L15 9L19 13L2 25M12 7L21 16M17 9L21 3Q27 1 24 7L19 11',
'U':'M3 4H23V23H3ZM3 10H23M3 17H23M10 4V23M17 4V23',
'I':'M2 24L16 10L19 13L5 26ZM19 1V7M23 5H27M24 10L26 12M14 3L16 5',
'O':'M1 5L9 13L1 21ZM25 5L17 13L25 21ZM13 3V5M13 10V14M13 19V22',
'P':'M2 24L7 8L17 6L23 12L15 20ZM3 23L12 14M12 11L15 14L12 17L9 14ZM15 5L19 2L27 10L23 13',
'A':'M3 3L23 11L14 15L11 23Z','S':'M3 11H16V23H3ZM10 4H24V16H10Z',
'D':'M3 4H23V24H3ZM4 5L22 22M4 10L17 23M4 16L10 22',
'F':'M6 4H25L20 10H2ZM6 10L2 16H20L25 10M20 16H25L20 22H2L6 16',
'G':'M4 5H23V22H4ZM8 5V22M12 5V22M16 5V22',
'H':'M6 13V8Q8 5 10 10V4Q12 1 14 5V10V5Q18 3 18 6V11Q23 5 22 12L19 23H9L3 13Z',
'J':'M3 3V23H25M9 20V13M15 20V4M21 20V9',
'K':'M3 5H23V21H3ZM1 13L10 5L17 12L9 20Z',
'L':'M2 12A11 7 0 1 1 24 12A11 7 0 1 1 2 12Z',
'Z':'M20 11A9 9 0 1 1 2 11A9 9 0 1 1 20 11M18 18L25 25',
'X':'M2 2H17V17H2ZM9 9H24V24H9Z',
'C':'M5 8A3 3 0 1 1 4.9 8L25 22M5 17A3 3 0 1 1 4.9 17L25 4',
'V':'M5 2L23 16L13 17L6 24Z','B':'M2 24L8 17L19 4L23 7L13 19L10 23Z',
'N':'M2 24L6 16L19 3L24 8L11 20ZM6 16L11 20','M':'M4 5H22V23H4Z',
'1':'M1 5H25V22H1ZM9 8L4 14L9 19M17 8L22 14L17 19',
'2':'M3 12H23V24H3ZM7 12V8A6 6 0 0 1 19 8V12M13 16V20',
'3':'M13 1V25M1 13H25M2 10L2 16M10 3H16M10 23H16M24 10V16',
'7':'M3 9H18V24H3ZM9 3H24V18H9Z','8':'M2 9H17V24H2ZM10 3H25V18H10Z',
'-':'M20 11A9 9 0 1 1 2 11A9 9 0 1 1 20 11M18 18L25 25M6 11H16',
'=':'M20 11A9 9 0 1 1 2 11A9 9 0 1 1 20 11M18 18L25 25M6 11H16M11 6V16',
'[':'M3 4H23V10H3ZM13 12V24M9 19L13 24L17 19',']':'M3 18H23V24H3ZM13 3V16M9 8L13 3L17 8',
}
FN=['R','C','M','G','S','L','K','Q','P','X','U','R']
def tool(symbol,c):
    path=SYMBOLS[symbol]
    return fill(path,c) if symbol in 'VM' else line(path,c,2.8 if symbol in 'JNBW3' else 1.7)

def notes(s,x,b,c):
    parts=s.split('.')
    return ''.join(text(t,x,b-i*15,13.4,c,76,.69,1,1) for i,t in enumerate(reversed(parts)))

def art(key,col,s,w,h,motif,shape):
    c=RED if col in ('ivory','sand') else CREAM
    if shape=='space':return ''
    if key=='Escape':
        return group(line('M4 4H69V49H4ZM37 49V60M20 60H53',c,4)+fill('M11 11H22V22H11ZM51 33H61V43H51Z',c),13,22)
    if key=='Bunny':
        return group(line('M4 72L11 31H23Q12 -6 22 2Q28 5 33 33Q38 0 44 2Q54 0 43 31H55L62 72Z',COLORS['ochre'],3),17,18)
    if key.startswith('F') and key[1:].isdigit():
        return text(s,8,52,30,c,75,.72,1)+group(tool(FN[int(key[1:])-1],c),66,78,.92)
    if key in ('ScrollLock','Pause','EndNum','PgDnNum'):
        c=COLORS['moss' if col=='ochre' else 'ochre']
    if key.startswith('Paper'):
        a,b={'B5':('176','250'),'A2':('420','594'),'A3':('297','420'),'A4':('210','297')}[s]
        return text(s,10,33,31,RED)+text(a,10,67,21,c,58)+text(b,10,95,21,c,58)
    if key.startswith('Numpad') or key=='Zero1u':
        aux={'1':'View.Actual.Size','2':'Lock.Selected.Artwork','3':'Hide.Selected.Artwork',
             '4':'Repeat.Pathfinder','5':'Make.Guides','6':'Reselect','7':'Make.Clipping.Mask',
             '8':'Make.Compound.Mask','0':'Fit On.Screen','00':'Fit On.Screen','+':'Zoom.In'}
        if s in ('/','*','-'):return sign(s,c)
        if s=='Enter':return text('Return',10,121,15,c)+text(s,10,163,32,c,84,.74,2)
        if s=='.':return circle(23,26,9,COLORS['ochre'])
        if s=='Num':return text(s,8,65,33,c,79,.75,1.5)
        if s=='9':c=COLORS['moss']
        body=text(s,9,h*.53 if s=='+' else 47,33 if s=='+' else 53,c,83,.73,2.4)
        return body+(notes(aux[s],w-8,h-9,c) if s in aux else '')
    if motif=='arrow':
        return arrow({'Up':-90,'Down':90,'Left':180,'Right':0}[s],c)+notes('Move.'+s,92,106,c)
    if s in SYMBOLS and s.isalpha():
        return text(s,9,47,50,c,69,.70,2)+group(tool(s,c),51,66,1.45)
    if len(s)==3 and s[1]==' ':
        t,b=s[0],s[-1]
        x=10
        extra={'4':'Repeat.Transform','5':'Make.Guides','6':'Reselect','0':'Fit On.Screen',
               ';':'Hide.Guides',"'":'Show.Grid',',':'Color','.':'Gradient','/':'None',chr(96):'Switch.Screen.Mode'}
        body=text(t,x,43,39,c,44,.75,1.5)+text(b,x,92,39,c,44,.75,1.5)
        if b in SYMBOLS:body+=group(tool(b,c),50,60,1.48)
        if b in extra:body+=notes(extra[b],w-7,96,c)
        if b=='\\' and w>120:body+=notes('Flip.Gradient',w-8,27,c)
        return body
    if shape=='iso':return text('Return',82,111,15,c)+text(s,81,156,32,c,84,.72,1.3)
    sup={'Enter':'Return','Shift':'Constrain','Caps Lock':'Precise Cursors','Caps Lk':'Precise Cursors',
         'Backspace':'Delete','Tab':'Hide / Show Panels'}.get(s,'')
    return text(s,10,63,30,c,w-(90 if shape=='stepped' else 18),.76,1.35)+text(sup,10,20,13,c,w-21)

def main():
    num={'NumLock','Zero1u','EndNum','PgDnNum'}
    folder=Path(__file__).parent
    kit=Plate(folder,'tut-designer','土酱设计狗',COLORS,art,lambda k:'originals/土酱设计狗 (%d).png'%(2 if k in num or k.startswith('Numpad') else 1))
    kit.rows(palette,{},'ivory','brick')
    kit.pad(lambda n:{'9':'ochre','Enter':'sand','+':'sand','.':'moss'}.get(n,'ivory'),'sand')
    add=kit.cap
    for k,s,x,y,r,col,h in [('EndNum','End',23,1.4,4,'moss',1),('PgDnNum','PgDn',24,1.4,4,'ochre',1),
                           ('Numpad5Plain','5',23,3.4,2,'ivory',1),('NumpadEnterRed','Enter',23,4.4,1,'brick',2),
                           ('Zero1u','0',19,6.4,1,'ivory',1),('Numpad00','00',20,6.4,1,'ivory',1)]:
        add(k,r,x,y,col,s,1,h,section='pad')
    def alt(k,r,x,y,s,w=1,col='sand',shape='standard'):
        add(k,r,x,7.45+y,col,s,w,2 if shape=='iso' else 1,shape,section='compat')
    add('Bunny',4,0,7.45,'moss','TUTKEYS',section='novel')
    for i,(s,c) in enumerate(zip(['B5','A2','A3','A4'],['ochre','lichen','sage','steel'])):
        add('Paper'+s,4,11+i,7.45,c,s,section='novel')
    alt('BackslashMod',3,10.5,1,'| \\',1.5)
    for i,c in enumerate(('sand','brick')):alt('ISO'+c.title(),3,12+i*1.5,1,'Enter',1.5,c,'iso')
    alt('SteppedCaps',2,0,2,'Caps Lk',1.75,shape='stepped')
    alt('PlainF',2,4.75,2,'F',1,'ivory')
    alt('PlainJ',2,7.75,2,'J',1,'ivory')
    alt('Slash1u',2,8.75,2,'| \\',1,'steel')
    alt('EnterSand',2,9.75,2,'Enter',2.25)
    for x,w in [(0,2),(2,1.25),(12.25,1.75),(14,1)]:alt(f'Shift{int(100*w)}',1,x,3,'Shift',w)
    alt('ExtraB',1,3.25,3,'B',1,'ivory')
    alt('Intl',1,4.25,3,'> <',1,'moss')
    for i,s in enumerate(('Alt','Fn','Ctrl','Delete')):alt(s+'1u',1,7.75+i,3,s)
    kit.tsangan('sand','ivory',11.45)
    for x,s,w in [(0,'Cmd',1.25),(1.25,'Cmd',1.25),(2.5,'Code',1),(11.5,'Opt',1),(12.5,'Opt',1.25),(13.75,'Opt',1.25)]:
        alt(s+str(int(x*100)),1,x,5,s,w)
    for i,(s,j) in enumerate([('Delete',0),('PgUp',1),('PgDn',2),('PgUp',2),('End',3),('PgDn',3)]):
        alt(s+'R'+str(4-j),4-j,15.5+(1 if i==3 else 2 if i==5 else 0),j,s)
    for s,x,y,c in [('Up',1,3,'moss'),('Left',0,4,'ochre'),('Down',1,4,'plum'),('Right',2,4,'steel')]:
        add('Accent'+s,1,15.5+x,7.45+y,c,s,section='compat',motif='arrow')
    kit.save()

if __name__=='__main__':main()
