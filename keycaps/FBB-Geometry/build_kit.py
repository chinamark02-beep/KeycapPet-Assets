"""Rebuild the supplied FBB GEOMET 200 set and QK100 Mk2 key selection on Windows."""
from collections import Counter
import json
from pathlib import Path

from press import Kit, arrows, letters, nav, pad, pairs, tsangan, p
from geometry_ink import (BLUE, RED, alpha, compass, front, geomet, label, mark, numpair,
                          pad_digit, phrase, stripes)


ROOT = Path(__file__).resolve().parent
COLORS = dict(ivory='#dedad1', warmgray='#afa99e', ocean='#056695')
kit = Kit(ROOT, 'fbb-geometry', 'FBB 几何', COLORS,
          'FBB · GEOMET 200. Vector reconstruction from the supplied kitting image.')
kit.doc.update(process='PBT · 热升华', nominalWallMm=1.7, profile='Cherry',
               sources={'sheet':'FBB几何.png'})


def add(code, row, x, y, draw=None, word=None, *, w=1, h=1, col='warmgray', sec='base',
        shape='standard', side=None):
    end = kit.add(code,row,x,y,col,draw,w,h,shape,sec,word,front(side) if side else None)
    item = kit.keys[-1]
    item.update(finish='PBT dye-sublimation',source='sheet',profile='Cherry R'+str(5-row))
    if side:
        item['frontLabel'] = side
    return end


def centered(word,width,height=17):
    return lambda W,H: label(word,width,height,W/2,H/2)


def start(word, width, c=BLUE):
    return label(word,width,18,15,55,c,left=True)


# ANSI and navigation. Keep the separated function groups and upper-left number pairs.
add('Escape',4,0,0,label('ESC',49,18),'ESC')
for i in range(12):
    code = 'F'+str(i+1)
    draw = label(code,45 if i >= 9 else 29,18,8,56,left=True)
    add(code,4,2+i+.5*(i//4),0,draw,col='warmgray' if 4<=i<=7 else 'ivory')

for j,(code,word,width) in enumerate([('PrintScreen','PRTSC',80),('ScrollLock','SCROLL',86),
                                     ('Pause','PAUSE',81)]):
    add(code,4,15.75+j,0,label(word,width),word)
for j,(code,top,low) in enumerate(pairs):
    add(code,4,j,1.32,numpair(top,low),top+low,col='ivory')
add('Backspace',4,13,1.32,start('BACKSPACE',148),'BACKSPACE',w=2)
tab_arrows = p('M144 26V46L122 36Z M122 58V78L144 68Z',BLUE)
add('Tab',3,0,2.32,start('TAB',48)+tab_arrows,'TAB',w=1.5)
add('CapsLock',2,0,3.32,start('CAPS LOCK',142),'CAPS LOCK',w=1.75)
add('Enter',2,12.75,3.32,start('ENTER',80,RED),'ENTER',w=2.25)
add('ShiftLeft',1,0,4.32,start('SHIFT',68),'SHIFT',w=2.25)
add('ShiftRight',1,12.25,4.32,start('SHIFT',68),'SHIFT',w=2.75)

suffixes = [[('BracketLeft','[{'),('BracketRight',']}')],
            [('Semicolon',';:'),('Quote',"'\"")],
            [('Comma',',<'),('Period','.>'),('Slash','/?')]]
for j,(chars,x) in enumerate(letters):
    for ch in chars:
        x=add('Key'+ch,3-j,x,2.32+j,alpha(ch),ch,col='ivory',side=ch,
              shape='homing' if ch in 'FJ' else 'standard')
    for code,chars in suffixes[j]:
        x=add(code,3-j,x,2.32+j,alpha(code),chars,col='ivory',side=chars)
add('Backslash',3,13.5,2.32,numpair('|','\\'),'|\\',w=1.5,col='ivory')

for i,(code,word,width) in enumerate(zip(nav, ('INSERT','HOME','PGUP','DELETE','END','PGDN'),
                                            (87,69,70,89,47,71))):
    add(code,4-i//3,15.75+i%3,1.32+i//3,label(word,width),word)
for direction,x,y in arrows:
    add('Arrow'+direction,1,15.75+x,4.32+y,compass(direction),direction)

# 6.25 U and 7 U bottom rows have different quantities of modifiers.
for extra in [False,True]:
    x=0
    sizes=tsangan if extra else [(j,6.25 if j==3 else 1.25) for j in range(8)]
    for i,w in sizes:
        code=['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight'][i]
        word=['CONTROL','SUPER','ALT',None,'ALT','SUPER','FUNC','CONTROL'][i]
        width=[118,82,43,None,43,82,65,118][i]
        if extra:
            code += 'Tsangan'
        x=add(code,1,x,10.76 if extra else 5.32,centered(word,width) if word else None,word or 'Space',
              w=w,col='warmgray' if word else 'ivory',sec='compat' if extra else 'base',
              shape='standard' if word else 'space')
    assert x==15

# Keypad. 3 and 7 have blank tops. On the 2 U 0 both legends sit over the left switch.
for j,(code,draw,word) in enumerate(zip(pad, (phrase('NUM','LOCK',56,68,17,gap=26),
        label('/',12,27,18),label('×',16,16,18),label('-',11,3,18)), ('NUM LOCK','/','×','-'))):
    add(code,4,19.4+j,1.32,draw,word,sec='pad')
for j,row in enumerate(('789','456','123','0.')):
    for i,ch in enumerate(row):
        code='Numpad'+('Decimal' if ch=='.' else ch)
        add(code,max(1,3-j),19.4+(2 if ch=='.' else i),2.32+j,pad_digit(ch),ch,
            w=2 if ch=='0' else 1,shape='homing' if ch=='5' else 'standard',
            sec='pad',col='ivory',side=ch)
add('NumpadAdd',3,22.4,2.32,label('+',18,18,18,133),'+',h=2,sec='pad')
add('NumpadEnter',1,22.4,4.32,centered('ENTER',89,19),'ENTER',h=2,sec='pad')

# The diagram tucks a 1 U pipe beside the lower half of ISO Enter. Its bounding box is
# shifted 0.25 U to the left in the tray to keep rectangular selection areas separate.
def extra(code,row,x,y,draw,word,**opts):
    add(code,row,x,y+6.76,draw,word,sec='compat',**opts)


extra('PipeR4',4,14,0,numpair('|','\\'),'|\\',col='ivory')
extra('ShortBack',3,12,1,centered('BACKSPACE',148,18),'BACKSPACE',w=1.5)
extra('ISOEnter',3,13.5,1,geomet(True),'GEOMET 200',w=1.5,h=2,shape='iso',col='ocean')
extra('CapsStepped',2,0,2,phrase('CAPS','LOCK',106,106,17,x=106.7,gap=25),
      'CAPS LOCK',w=1.75,shape='stepped')
extra('PipeR2',2,12.5,2,p('M18 30L51 56L18 82Z M51 30L85 56L51 82Z',BLUE),
      '|\\',col='ivory',side='|\\')
extra('Shift200',1,0,3,start('SHIFT',68),'SHIFT',w=2)
extra('BExtra',1,2,3,alpha('B'),'B',col='ivory',side='B')
extra('ZeroExtra',1,3,3,label('INS',42),'0',col='ivory',side='0')
extra('Shift175',1,13.25,3,start('SHIFT',68),'SHIFT',w=1.75)
for i,(code,word,width) in enumerate([('Alt1','ALT',44),('Ctrl1','CTRL',61),('Fn1','FN',34)]):
    extra(code,1,15.75+i,4,label(word,width),word)
for x,w in [(4,2.25),(6.25,2.75)]:
    add('Split'+str(int(100*w)),1,x,11.76,None,'Space',w=w,shape='space',sec='space',col='ivory')

# Theme keys in the same order as the reference. K0–K3 appear on two distinct sets.
def novel(code,row,x,y,draw,word,**opts):
    add(code,row,x+15.75,y+6.76,draw,word,sec='novel',**opts)


for i,(word,width,name) in enumerate([('SKIP',56,'Arc'),('ABORT PT',85,'Squares'),
                                      ('HELP',61,'Hourglass'),('TERM.',73,'Cross')]):
    side='K'+str(i)
    draw=phrase('ABORT','PT',85,29,17,gap=24) if i==1 else label(word,width)
    novel('Command'+side,4-i,0,i,draw,word,side=side)
    novel('Symbol'+side,4-i,1,i,mark(name),name,side=side)
for i,name in enumerate(('Petals','Bars','Arcs','DotGrid')):
    novel('Novel'+name,4-i,2,i,mark(name),name)
for i,name in enumerate(('Emblem','Mountains','FBB')):
    novel('Novel'+name,4,i+3,0,mark(name),name,col='ocean' if i==1 else 'warmgray')
novel('GeometEnter',2,3,2,geomet(),'GEOMET 200',w=2.25,col='ocean')
for j,w in enumerate((1.25,1.5)):
    for i,which in enumerate(('Left','Right')):
        novel('Stripe'+str(int(w*100))+which,1,3+w*i,3+j,stripes,'Stripes',w=w)

assert Counter(k['section'] for k in kit.keys)==dict(base=87,pad=17,compat=19,space=2,novel=20)
assert sum('frontArt' in k for k in kit.keys)==55
assert sum(k['art'] is not None for k in kit.keys)==139
kit.finish()

board = json.loads((ROOT.parent.parent/'keyboards/QK100MK2/3d/studio/layout.json').read_text('utf-8-sig'))['keys']
lookup = {k['code']:k['code'] for k in board}
lookup['Fn']='Fn1'
keys = {k['id']:k for k in kit.keys}
assert len(lookup)==len(set(lookup.values()))==100 and set(lookup.values())<=kit.ids
changed_rows = set()
for slot in board:
    k = keys[lookup[slot['code']]]
    assert (k['w'],k['h'])==(slot['u'],slot['v']), k['id']
    if k['row'] != (4,4,3,2,1,1)[slot['row']]:
        changed_rows.add(k['id'])
assert changed_rows == {'End','Delete','PageUp','PageDown'}, changed_rows

preview = dict(initial='base',mounted={'Escape':'NovelMountains','Enter':'GeometEnter'},
               finish='Cherry · 1.7 mm PBT 热升华 · 顶印与前印',
               scopeLabels={'mounted':'蓝色 GEOMET 200','novel':'几何主题键'},
               closeup=['KeyE','KeyR','KeyT','KeyD','KeyF','KeyG','KeyX','KeyC','KeyV'])
for path,data in [('qk100-map.json',lookup),('presentation.json',preview)]:
    (ROOT/path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
