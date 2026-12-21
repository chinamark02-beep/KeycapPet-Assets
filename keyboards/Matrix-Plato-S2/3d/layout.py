"""Coordinates are in millimetres from the rear left, local to the 6 degree deck."""
from pathlib import Path
import json,math
HERE=Path(__file__).resolve().parent
BOARD=HERE.parent
LIB=BOARD.parents[1]
HOSE=LIB/'keycaps/Monster-Rubber-Hose'
W,D,U=363.,143.,19.05
X=(W-18.25*U)/2
Y=10.8
Y1=Y+1.30*U
NAV=X+15.25*U
TILT=math.radians(6)
COLORS={'sunflower':('葵花黄','D99D4A'),'sea':('海蓝','4B73A9')}
VIEWS=['top','typing','front','left','rear']
def dump(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def grid():
 kit={k['id']:k for k in json.loads((HOSE/'kit.json').read_text('utf-8-sig'))['keys']}
 result=[]
 def row(y,x,codes):
  for c in codes.split():
   name={'Escape':'NovelFist','PrintScreen':'NovelOne','ScrollLock':'NovelGrin','Pause':'NovelPoint','CapsLock':'CapsStepped'}.get(c,c)
   if c in ('ControlLeft','AltLeft','Space','AltRight','ControlRight'):name=c+'Tsangan'
   k=kit[name]
   assert k['h']==1
   result.append(dict(code=c,cap=name,x=X+(x+k['w']/2)*U,y=y+.5*U,u=k['w'],profile=k['profile'],art=k.get('art')))
   x+=k['w']
  return x
 row(Y,0,'Escape')
 for i in range(3):row(Y,2+i*4.5,' '.join('F%d'%(4*i+j) for j in range(1,5)))
 row(Y,15.25,'PrintScreen ScrollLock Pause')
 for i,line in enumerate(('Backquote Digit1 Digit2 Digit3 Digit4 Digit5 Digit6 Digit7 Digit8 Digit9 Digit0 Minus Equal Backspace',
  'Tab KeyQ KeyW KeyE KeyR KeyT KeyY KeyU KeyI KeyO KeyP BracketLeft BracketRight Backslash',
  'CapsLock KeyA KeyS KeyD KeyF KeyG KeyH KeyJ KeyK KeyL Semicolon Quote Enter',
  'ShiftLeft KeyZ KeyX KeyC KeyV KeyB KeyN KeyM Comma Period Slash ShiftRight')):
  assert row(Y1+i*U,0,line)==15
 row(Y1,15.25,'Insert Home PageUp')
 row(Y1+U,15.25,'Delete End PageDown')
 row(Y1+3*U,16.25,'ArrowUp')
 row(Y1+4*U,15.25,'ArrowLeft ArrowDown ArrowRight')
 row(Y1+4*U,0,'ControlLeft')
 assert row(Y1+4*U,2.5,'AltLeft Space AltRight')==12.5
 assert row(Y1+4*U,13.5,'ControlRight')==15
 assert len(set(k['cap']for k in result))==len(set(k['code']for k in result))==84
 return result
def manifest():
 rows=grid()
 dump(HERE/'keymap.json',rows)
 packages=[]
 for color,(zh,_) in COLORS.items():
  combo=color+'-hose'
  layout=dict(width=round(W*4),height=round(D*4),frames=7,keys=[
   dict(code=k['code'],x=round((k['x']-k['u']*U/2+.35)*4),y=round((k['y']-U/2+.35)*4),
        w=round((k['u']*U-.7)*4),h=round((U-.7)*4)) for k in rows])
  dump(HERE/'builds'/combo/'layout.json',layout)
  packages.append(dict(id='matrix-plato-s2-'+color,name='Matrix PLATO · 花 · '+zh+' · 怪物橡皮管',
   menu=dict(model='Matrix PLATO · 花',color=zh,keycaps='怪物橡皮管'),combination=combo,
   keycaps='Monster-Rubber-Hose',keyCount=len(rows),layout='3d/builds/'+combo+'/layout.json',
   capabilities=dict(modes=['3d'],views=VIEWS,pawViews=['typing','left'],effects=['color'],lighting=['off'])))
 dump(BOARD/'assemblies.json',dict(assemblies=packages))
if __name__=='__main__':manifest()
