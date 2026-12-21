"""Matrix CODE SOLO, plate marked SOLO63. All dimensions mm."""
from pathlib import Path
import math,json
HERE=Path(__file__).resolve().parent
LIB=HERE.parents[3]
KIT=LIB/'keycaps/Ancore-Light'
U=19.05
W,D,H=298.5,112.,16.6
TILT=math.radians(8.25)
X=(W-15*U)/2
Y=(D-5*U)/2+1.05
VIEWS=['top','typing','front','left','rear','hero','macro','side']
def dump(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
rows=[
'Escape Digit1 Digit2 Digit3 Digit4 Digit5 Digit6 Digit7 Digit8 Digit9 Digit0 Minus Equal Backspace',
'Tab KeyQ KeyW KeyE KeyR KeyT KeyY KeyU KeyI KeyO KeyP BracketLeft BracketRight Backslash',
'CapsLock KeyA KeyS KeyD KeyF KeyG KeyH KeyJ KeyK KeyL Semicolon Quote Enter',
'ShiftLeft KeyZ KeyX KeyC KeyV KeyB KeyN KeyM Comma Period Slash ShiftRight ArrowUp Delete',
'ControlLeft MetaLeft AltLeft Space AltRight Fn ArrowLeft ArrowDown ArrowRight']
def grid():
 kit={k['id']:k for k in json.loads((KIT/'kit.json').read_text('utf8'))['keys']}
 theme=json.loads((LIB/'keyboards/EVO80/3d/scarlet/ancore-light.json').read_text('utf8'))
 theme.update(ShiftLeft='Shift2',ShiftRight='Shift1',AltRight='Alt1u',Fn='FnTsangan',Delete='DeleteR1')
 mapped=[]
 for r,line in enumerate(rows):
  x=0
  for code in line.split():
   k=kit[theme[code]]
   assert k['row']==max(1,4-r) and k['h']==1
   mapped.append(dict(code=code,cap=k['id'],u=k['w'],row=r,profile='R'+str(min(4,r+1)),x=X+(x+k['w']/2)*U,y=Y+(r+.5)*U,color=k['color'],art=k.get('art')))
   x+=k['w']
  assert x==15
 assert len(set(k['cap'] for k in mapped))==len(set(k['code'] for k in mapped))==64
 return mapped
# Green screw points digitised on the supplied screenshot. The two
# closely spaced pairs are independent options, model as slots.
pins=[(71,1656),(68,1671),(453,1653),(482,1656),(793,1625),(828,1666),(312,1709),(651,1709),(227,1769),(453,1769),(736,1769),(128,1855),(128,1850),(482,1868),(793,1866),(849,1852)]
def platepos(x,y):return X+(x-57.45)*U/56.55,Y+(y-1597.2)*U/56.55
if __name__=='__main__':
 dump(HERE/'keys.json',grid())
 print([(k['code'],k['color'])for k in grid() if k['row']>=3])
