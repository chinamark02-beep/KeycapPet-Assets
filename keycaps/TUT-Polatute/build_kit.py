"""Reproduce the white/violet Polatute keyboard and its camera control keys."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'TUT-Designer'))
from plate import Plate, text, line, fill, circle, group, arrow, sign

COLORS={'milk':'#f3f1ec','fog':'#e3e2df','purple':'#504584','plum':'#774487','violet':'#59498e'}
DARK='#464453'
WHITE='#fffbed'

def palette(k):
    if k.startswith(('Key','Bracket')) or k in ('Slash','Comma','Period','Quote','Semicolon','Backslash'):return 'milk'
    if k in ('Escape','Backquote','Minus','Equal','Backspace','Insert','Home','PageUp','Space') or k.startswith('Digit'):return 'purple'
    if k.startswith('F') and k[1:].isdigit() and 5<=int(k[1:])<=8:return 'milk'
    return 'fog'

def lens(i,c):
    body=circle(50,55,29,c,3)
    if i==0:return body+circle(50,55,23,c)
    if i==1:return body+circle(50,55,25,c,1.4)
    if i==2:return body+circle(50,55,20,c,4)+fill('M42 36L50 45L61 35Z',c)
    return body+circle(50,55,22,c,1.75)+line('M47 31V37M56 32V37M38 35L41 40',c,1.8)

def marker(key,w):
    if key in ('Fn','MetaRightTsangan'):
        return ''.join(circle(w-23-12*i,79+10*j,2.3,DARK) for i in range(4) for j in range(2))
    tint={'ControlLeft':'#83adce','MetaLeft':'#9aced4','MetaRight':'#daec79',
          'AltLeft':'#f4c979','AltRight':'#a0ddc2','ControlRight':'#d14761'}[key.replace('Tsangan','')]
    if key=='MetaLeftTsangan':return ''
    x=w-67
    if key.startswith('Control'):
        return group(line('M0 0H28Q39 0 39 10T28 20H0Q-11 20 -11 10T0 0Z',tint,1.4)+
                     circle(3,10,7.3,tint)+line('M-16 5V15M44 5V15M47 15H41',tint,2),x,75)
    return circle(w-48,84,9,tint)+line(f'M{w-33} 80v8M{w-64} 80v8',tint,1.45)

def reel(c):
    return circle(0,0,19,c,4)+circle(0,0,15,c,1.3)+line('M-15 33H15V147H-15Z',c,2)+''.join(line(f'M{x} 34V146',c,2) for x in [-9,-3,3,9])

def graphic(k,col,c,w):
    if k.startswith('Lens'):return lens(int(k[-1]),c)
    if k=='ReelVert':return group(reel(c),50,50)
    if k=='ReelISO':return group(reel(c),w*.63,53,1.06)
    if k=='ReelSlot':
        return group(line('M-91 -16H91V16H-91ZM-85 -9H85V7H-85ZM-85 -5H85M-85 0H85',c,2.6),w/2,56)
    if k=='Sun':return lens(3,c)
    if k=='Exposure':return lens(0,c)
    if k=='Focus':return lens(1,c)
    if k=='Timer':return lens(2,c)
    if k.startswith('Plus'):return line('M32 52H70M51 33V71',c,7)
    if k=='Adjust':return line('M22 23H79V81H22ZM32 52H69M51 33V71',c,4)
    if k=='Bars':return ''.join(line(f'M30 {34+i*9}H70',c,6) for i in range(6))
    if k=='Aperture':return line('M21 24H79V83H21ZM33 36H67V71H33ZM42 44V62H59V44Z',c,3)
    if k=='Shutter':return line('M21 24H79V83H21ZM27 32H73V75H27ZM21 24L28 32M79 24L72 32M21 83L27 75M79 83L73 75',c,3)+fill('M30 34H64V44H46V55H30Z',c)
    if k=='Film':return line('M36 23H67V80H36ZM45 23V80M59 23V80M31 60V76H36',c,3)
    if k in ('On','Off'):
        off=k=='Off'
        return line('M20 24H80V83H20Z',c,3)+fill('M20 24H80V54H20Z' if off else 'M20 54H80V83H20Z',c)+text(k.upper(),50,75 if off else 47,20,c,49,.8,2,.5)
    raise ValueError(k)

def art(k,col,s,w,h,motif,shape):
    c=WHITE if col in ('purple','plum','violet') else DARK
    if motif=='graphic':return graphic(k,col,c,w)
    if shape=='space':return ''
    if motif=='arrow':return group(arrow({'Left':180,'Right':0,'Up':-90,'Down':90}[s],c),-6,0,.95)
    if s=='Tab':return group(line('M0 0V12M0 6H40M40 15V27M40 21H0',c,2)+fill('M2 6L12 1V11ZM40 21L30 16V26Z',c),8,45)
    if s=='Shift' or k.startswith('Caps'):
        return group(line('M0 -17L15 -2H8V14H-8V-2H-15Z',c,2.6),24,56,1,180 if k.startswith('Caps') else 0)
    if s=='Enter' or s=='Backspace':
        x=24 if k=='NumpadEnter' else 15
        stem=40 if s=='Backspace' or k=='NumpadEnter' else 86
        return group(line(f'M0 0H{stem}'+('V-18' if s=='Enter' else ''),c,2.6)
                     +fill('M-5 0L14 -10L9 0L14 10Z',c),x,138 if k=='NumpadEnter' else 56)
    if s in ('/','*','-'):return sign(s,c)
    if s=='+':return text(s,8,h*.5,33,c)
    if len(s)==3 and s[1]==' ':return text(s[0],8,41,36,c,52,.66)+text(s[-1],8,91,36,c,52,.66)
    if s.isdigit() or (len(s)==1 and s.isupper()) or s=='.':return text(s,7,44,43,c,72,.66)
    if k.replace('Tsangan','') in ('ControlLeft','ControlRight','MetaLeft','MetaRight','AltLeft','AltRight','Fn'):
        return text(s,12,35,23,c,w-21,.63)+marker(k,w)
    return text(s,8,63,25,c,w-16,.68,.85)

def main():
    kit=Plate(Path(__file__).parent,'tut-polatute','土酱复古白紫',COLORS,art,lambda k:'originals/土酱复古白紫.png')
    kit.rows(palette,{},'purple','plum')
    kit.pad(lambda n:'fog' if n in ('Enter','+') else 'milk','purple')
    def extra(k,r,x,y,s='',w=1,col='fog',shape='standard'):
        kit.cap(k,r,x,7.4+y,col,s,w,shape=shape,section='compat')
    def novel(k,r,x,y,col,w=1,h=1,shape='standard'):
        kit.cap(k,r,x,y,col,k,w,h,shape,'novel','graphic')
    for i,s in enumerate(['End','PgDn']):kit.cap(s+'R4',4,23+i,1.4,'purple',s,section='compat')
    novel('ReelVert',1,23,4.4,'purple',1,2)
    extra('EscWhite',4,0,0,'ESC')
    for i,col in enumerate(('plum','purple','purple','plum')):novel('Lens'+str(i),4,11+i,7.4,col)
    extra('BarWide',3,12,1,'| \\',1.5)
    novel('ReelISO',3,13.5,8.4,'fog',1.5,2,'iso')
    extra('CapsStepped',2,0,2,'Caps Lock',1.75,shape='stepped')
    extra('PlainF',2,4.75,2,'F',1,'milk')
    extra('PlainJ',2,7.75,2,'J',1,'milk')
    extra('Bar1u',2,10.5,2,'| \\',1,'milk')
    novel('ReelSlot',2,11.5,9.4,'purple',2.25)
    for x,w in [(0,2),(2,1.25),(12.25,1.75),(14,1)]:extra(f'Shift{int(100*w)}',1,x,3,'Shift',w)
    extra('Intl',1,3.25,3,'> <',1,'milk')
    extra('ExtraB',1,6.25,3,'B',1,'milk')
    extra('Zero1u',1,8.25,3,'0',1,'milk')
    for i,s in enumerate(['Ctrl','Alt','Fn']):extra(s+'1u',1,9.25+i,3,s)
    kit.tsangan('fog','purple',11.4)
    for i,group in enumerate([['Sun','Shutter','Off'],['Exposure','Aperture','On'],['Focus','Film','Adjust'],['Timer','Plus0','Bars'],['Plus1','Plus2','Plus3']]):
        for j,name in enumerate(group):
            col='violet' if j==0 or i==4 or (j==1 and i==3) else 'plum' if j==1 or i==3 else 'fog'
            novel(name,max(4-i,1),15.5+j,7.4+i,col)
    kit.save()
if __name__=='__main__': main()
