"""Ticktype DP104 ANSI, mm in deck space, X right / Z towards the user."""
import json
from pathlib import Path
pitch=19.05
x0=-pitch*11.25
zs=[-48.4,-24.5875,-5.5375,13.5125,32.5625,51.6125]
keys=[]
def group(line,x,names):
    for part in names.split():
        code,*dims=part.split('/')
        w,h=(list(map(float,dims))+[1,1])[:2]
        keys.append(dict(code=code,x=round(x0+pitch*(x+w/2),6),z=round(zs[line]+(h-1)*pitch/2,6),w=w,h=h,row=[4,4,3,2,1,1][line]))
        x+=w
    return x
group(0,0,'Escape')
for j,offset in enumerate([2,6.5,11]):
    group(0,offset,' '.join('F'+str(j*4+i+1) for i in range(4)))
group(0,15.25,'PrintScreen ScrollLock Pause')
for i,name in enumerate([
 'Backquote '+' '.join('Digit'+j for j in '1234567890')+' Minus Equal Backspace/2',
 'Tab/1.5 '+' '.join('Key'+j for j in 'QWERTYUIOP')+' BracketLeft BracketRight Backslash/1.5',
 'CapsLock/1.75 '+' '.join('Key'+j for j in 'ASDFGHJKL')+' Semicolon Quote Enter/2.25',
 'ShiftLeft/2.25 '+' '.join('Key'+j for j in 'ZXCVBNM')+' Comma Period Slash ShiftRight/2.75',
 'ControlLeft/1.25 MetaLeft/1.25 AltLeft/1.25 Space/6.25 AltRight/1.25 MetaRight/1.25 ContextMenu/1.25 ControlRight/1.25'
]):
    assert group(i+1,0,name)==15
group(1,15.25,'Insert Home PageUp')
group(2,15.25,'Delete End PageDown')
group(4,16.25,'ArrowUp')
group(5,15.25,'ArrowLeft ArrowDown ArrowRight')
for i,name in enumerate(['NumLock NumpadDivide NumpadMultiply NumpadSubtract','Numpad7 Numpad8 Numpad9 NumpadAdd/1/2','Numpad4 Numpad5 Numpad6','Numpad1 Numpad2 Numpad3 NumpadEnter/1/2','Numpad0/2 NumpadDecimal']):
    group(i+1,18.5,name)
assert len(keys)==len({k['code'] for k in keys})==104
cuts=[]
def opening(name,u,n,back,front,r=1.2,right=0):
    cuts.append(dict(name=name,x=round(x0+(u+n/2)*pitch+right/2,5),z=round((front+back)/2,6),w=round(pitch*n+.68+right,5),d=round(front-back,6),r=r))
def span(name,u,n,start=0,end=0):
    opening(name,u,n,zs[start]-9.865,zs[end]+9.865)
opening('esc',0,1,-59.35,-37.45,1.92,7.3)
cuts[-1].update(w=28.18,x=-201.7125)
for i,u in enumerate([2,6.5,11]):span('f'+str(i*4+1),u,4)
span('system',15.25,3)
span('main',0,15,1,5)
opening('nav',15.25,3,zs[1]-9.865,15.35,2.5)
span('num',18.5,4,1,5)
cuts.append(dict(name='display',x=176.2125,z=-50.4,w=77.2,d=23.4,r=1.5))
cfg=dict(w=437.58,d=138.1,tilt=6,front=19.6,pitch=pitch,travel=3.5,keys=keys,openings=cuts,arrow=dict(x=104.775,z=zs[-1]))
for i,k in enumerate(keys):
    for m in keys[i+1:]:
        assert abs(k['x']-m['x'])+1e-5 >= (k['w']+m['w'])*pitch/2 or abs(k['z']-m['z'])+1e-5 >= (k['h']+m['h'])*pitch/2
Path(__file__).with_suffix('.json').write_text(json.dumps(cfg,indent=2),'utf-8')
