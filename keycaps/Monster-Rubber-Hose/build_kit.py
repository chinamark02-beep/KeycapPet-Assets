"""Monster Lab 17, The Rainbow Nation. Dimensions are key units, not pixels."""
from pathlib import Path
import json
from collections import Counter
from press import Kit,g,l,box,circle,letters,nav,pad,arrows,tsangan,pairs
from monster_ink import text,modifier,arrows_ink,dual,dart
from novelties import art

root=Path(__file__).resolve().parent
palette=dict(white='#efebed', pearl='#e1ddd9', mint='#cfeabb',sky='#70c4ee',
             apricot='#f4c78b',lilac='#bc9adc',berry='#ed88b1')
kit=Kit(root,'monster-rubber-hose','怪物橡皮管',palette,
        'MONSTER Lab Design · 17 · The Rainbow Nation. Based on supplied kit and mounted photograph.')
kit.doc.update(process='PBT · 热升华',nominalWallMm=1.7,profile='Cherry',
    sources={'sheet':'橡皮管 (1).png','photo':'橡皮管 (2).png'})
black='#191521'
ink=dict(v='#9987bf',g='#9cb44b',p='#da6494',a='#e3a04f',b='#4ab8cc',s='#a995ac')
# Each cell contains independent optical positions: upper, middle and lower.
second={
 'Q':'--Йs','W':'--Цp','E':'Уv','R':'Кg','T':'Еv','Y':'Нb','U':'Гs',
 'I':'Шv-Хb','O':'Щs-Ъa','P':'Зs-∫p','A':'Фb','S':'Ыv','D':'Вa','F':'Аp','G':'Пb',
 'H':'--Рa','J':'--Оs','K':'--Лg','L':'Дa-βp','Z':'Яs','X':'Чg','C':'Сb','V':'Мs',
 'B':'Иv','N':'Тb','M':'Ьa','BracketLeft':'ЗpЁsëb','BracketRight':'Дp¤gØv',
 'Semicolon':'ðbάaÄs','Quote':'ЭsΔpЯb','Comma':'ûs-ëb','Period':'ЮpΛvЖg',
 'Slash':'→p-←s','Digit2':'"v','Digit3':'№b','Digit4':';a','Digit6':':g','Digit7':'?s','Backquote':'--Ёv'}
def secondary(code):
    if code=='Backslash':
        return text('Return',101,11,16,ink['g'],66,2.3)+circle(67,54,5,ink['b'])+dart(104,92,0,ink['p'],1.28)
    spec=second.get(code,'')
    out=''
    for j,(x,y) in enumerate(((73,30),(54,57),(73,86))):
        if not spec: break
        if spec[0]=='-':
            spec=spec[1:]
            continue
        ch,c=spec[:2]
        spec=spec[2:]
        if code=='J': x=80
        if ch in '←→':
            out+=dart(x-15 if ch=='←' else x+15,y,0 if ch=='←' else 180,ink[c],.72)
            continue
        height=14 if ch=='"' else 21 if code.startswith('Digit') else 23
        width=33 if ch in 'ЖЩШЫЮ№Ф' else 22 if ch not in ':";∫' else 15
        out+=text(ch,x-width/2,y-height/2,height,ink[c],width,2.1)
    assert not spec
    return out
def add(code,row,x,y,color,draw=None,w=1,h=1,shape='standard',sec='base',label=None):
    newx=kit.add(code,row,x,y,color,draw,w,h,shape,sec,label)
    kit.keys[-1].update(finish='PBT dye-sublimation',source='sheet',profile='Cherry R'+str(5-row))
    return newx
def single(ch):
    return text(ch,15,15,34 if ch!='Q' else 37,black,39,2.4)
def m(word):
    return modifier(word,black)
def symbol_pair(code,chars):
    return g(dual(chars,black),'translate(3 2) scale(.97)')+secondary(code)
# Standard ANSI 104. Top two rows labelled R4 by the vendor.
add('Escape',4,0,0,'pearl',m('Esc'),label='Esc')
for i in range(12):
    key='F'+str(i+1)
    add(key,4,1.85+i+(i//4)*.6,0,'pearl' if 4<=i<8 else 'white',m(key))
for j,(key,word) in enumerate(zip(('PrintScreen','ScrollLock','Pause'),('Print','Scroll','Pause'))):
    add(key,4,15.9+j,0,'pearl',m(word),label=word)
for i,(key,a,b) in enumerate(pairs):
    chars=a+b if i else '~•'
    add(key,4,i,1.26,'white',symbol_pair(key,chars),label=chars)
add('Backspace',4,13,1.26,'pearl',m('Backspace'),2,label='BackSpace')
suffixes=[[('BracketLeft','{['),('BracketRight','}]'),('Backslash','|\\')],
          [('Semicolon',':;'),('Quote','"\'')],[('Comma','<,'),('Period','>.'),('Slash','?/')]]
for row,(chars,x) in enumerate(letters):
    for ch in chars:
        x=add('Key'+ch,3-row,x,2.26+row,'white',single(ch)+secondary(ch),
              shape='homing' if ch in 'FJ' else 'standard',label=ch)
    for key,spec in suffixes[row]:
        x=add(key,3-row,x,2.26+row,'white',symbol_pair(key,spec),1.5 if key=='Backslash' else 1,label=spec)
for key,word,x,y,w,col in [('Tab','Tab',0,2,1.5,'pearl'),('CapsLock','CapsLock',0,3,1.75,'mint'),
 ('Enter','Enter',12.75,3,2.25,'sky'),('ShiftLeft','Shift',0,4,2.25,'apricot'),('ShiftRight','Shift',12.25,4,2.75,'apricot')]:
    add(key,5-y,x,y+.26,col,m(word),w,label=word)
for j,(code,word) in enumerate(zip(nav,('Ins','Home','PgUp','Del','End','PgDn'))):
    add(code,4-j//3,15.9+j%3,1.26+j//3,'pearl',m(word),label=word)
for d,x,y in arrows:add('Arrow'+d,1,15.9+x,4.26+y,'pearl',arrows_ink(d,black),label=d)
for extra in [False,True]:
    x=0
    for j,w in (tsangan if extra else [(i,6.25 if i==3 else 1.25) for i in range(8)]):
        key=['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight'][j]
        word=['Ctrl','Win','Alt',None,'Alt','Win','Fn','Ctrl'][j]
        col=['lilac','sky','berry','white','lilac','berry','mint','lilac'][j]
        if extra and j==5:key,word,col='Fn1','Fn','mint'
        elif extra:key+='Tsangan'
        x=add(key,1,x,6.29 if extra else 5.26,col,m(word) if word else None,w,
              shape='standard' if word else 'space',sec='compat' if extra else 'base',label=word or 'Space')
    assert x==15
# Decimal point and homing bar follow the kit, rather than alternate navigation legends.
for j,(code,word) in enumerate(zip(pad,['Num','÷','×','−'])):
    draw=[m('Num'),circle(29,41,3.4,black)+box(12,54,34,4.6,black)+circle(29,72,3.4,black),
          l('M12 45L34 67M12 67L34 45',black,4.6),box(12,54,30,4.8,black)][j]
    add(code,4,19.65+j,1.26,'pearl',draw,sec='pad',label=word)
for j,chars in enumerate(('789','456','123','0.')):
    for i,ch in enumerate(chars):
        code='Numpad'+('Decimal' if ch=='.' else ch)
        add(code,max(1,3-j),19.65+(2 if ch=='.' else i),2.26+j,'white',
            circle(17,32,5,black) if ch=='.' else single(ch),2 if ch=='0' else 1,
            shape='homing' if ch=='5' else 'standard',sec='pad',label=ch)
add('NumpadAdd',3,22.65,2.26,'sky',l('M12 132H50M31 113V151',black,5),1,2,sec='pad',label='+')
add('NumpadEnter',1,22.65,4.26,'berry',m('PadEnter'),1,2,sec='pad',label='Enter')
add('BExtra',1,19.65,6.29,'white',single('B')+text('И',63,19,23,ink['p']),sec='compat',label='B')
add('ZeroExtra',1,20.65,6.29,'white',single('0'),sec='compat',label='0')
# Alternate prints. Preserve even the gloves and faces not used on the QK100.
for i,(x,y,name) in enumerate([(0,0,'badge'),(1.88,0,'cheer'),(2.88,0,'lashes'),(3.88,0,'horns'),(4.88,0,'fist'),
    (12,0,'one'),(13,0,'snap'),(14,0,'wave'),(15.9,0,'point'),(16.9,0,'blush'),(17.9,0,'grin'),
    (15.9,1,'tongue'),(15.9,2,'smile'),(16.9,2,'laugh')]):
    shade=['white','mint','berry','lilac','sky'][i] if i<5 else 'pearl'
    add('Novel'+name.title(),4-y,x,7.9+y,shade,g(art(name),'translate(0 8)'),sec='novel',label=name)
    if name in ('fist','one','grin'):kit.keys[-1]['source']='sheet+photo'
def extra(key,row,x,y,col,draw,w=1,h=1,shape='standard'):
    add(key,row,x,7.9+y,col,draw,w,h,shape,sec='compat')
extra('CapsStepped',2,0,2,'pearl',modifier('Caps',black,True),1.75,1,'stepped')
extra('ShortBack',3,12,1,'pearl',m('BackInline'),1.5)
extra('ISOEnter',3,13.5,1,'pearl',m('ISO'),1.5,2,'iso')
extra('WhiteEnter',2,10.25,2,'pearl',m('Enter'),2.25)
extra('Pipe2',2,12.5,2,'white',dual('|\\',black)+text('(',68,9,26,ink['a'])+text('Э',65,78,22,ink['g'])+text('“',44,46,14,ink['p']))
for x,w in [(0,2.25),(2.34,1.25),(3.67,1),(11.2,1.75),(13,2)]:
    extra('Shift'+str(int(w*100)),1,x,3,'apricot',m('ShiftIcon' if w==1 else 'Shift'),w)
for j,(word,col) in enumerate(zip(['Ctrl','Win','Alt'],['lilac','berry','berry'])):extra(word+'1',1,7+j,3,col,m(word))
for j,(key,word) in enumerate(zip(('Delete','End','PageDown'),('Del','End','PgDn'))):extra(key+'R1',1,15.9+j,3,'pearl',m(word))
for i,(x,w) in enumerate([(0,2.25),(2.4,2.75),(5.35,3)]):
    add('Split'+str(i+1),1,x,13.38,'white',None,w,shape='space',sec='space',label='Space')
assert Counter(k['section'] for k in kit.keys)==dict(base=87,pad=17,compat=25,space=3,novel=14)
kit.finish()
board=json.loads((root.parent.parent/'keyboards/QK100MK2/3d/studio/layout.json').read_text('utf-8-sig'))['keys']
lookup={k['code']:k['code'] for k in board}
lookup.update(Escape='NovelFist',Fn='Fn1')
assert len(lookup)==100 and set(lookup.values())<=kit.ids
for path,data in [('qk100-map.json',lookup),('presentation.json',dict(initial='mounted',mounted={'Escape':'NovelFist'},
    finish='Cherry · 1.7 mm PBT 热升华',scopeLabels={'mounted':'蓝色手势','novel':'橡皮管主题键'},
    closeup=['KeyQ','KeyW','KeyE','KeyA','KeyS','KeyD','KeyZ','KeyX','KeyC']))]:
    (root/path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
