from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,sys,json,subprocess,hashlib
X=Path('work/hx20')
K=Path('outputs/KeycapPet')
J=K/'library/keycaps/GLOVE-HX20'
O=Path('outputs/HX20-EVO75')
sys.path[:0]=[str(X/'nov'),str(X/'alpha'),str(K/'library/keycaps/FBB-French')]
import nov,alpha,press
for p in ['2d/art','2d/front','3d/model','3d/source']: (J/p).mkdir(exist_ok=True,parents=True)
(X/'mask').mkdir(exist_ok=True)
def dump(f,d): f.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
layout=json.loads((K/'library/keycaps/EVO75-Basalt/kit.json').read_text(encoding='utf-8-sig'))['keys']
keys={k['id']:k for k in layout}
codes=list(keys)
names=['实拍混搭 · 琥珀与透红','NOV-AB · 朱红与象牙','NOV-CD · 驼色与奶白','NOV-GT · 透红与岩灰','LED-22 · 点阵扩展','BASE-LED · 原配对照']
# A: vermilion, B: red on ivory. C: ochre, D: ochre on ivory. G: translucent scarlet, T: grey brown.
fits={}
nav='Home PageUp PageDown'.split()
arrows='ArrowLeft ArrowUp ArrowDown ArrowRight'.split()
for i in range(1,7):
 d={k:('M' if k in ['F5','F6','F7','F8'] or (k[0]!='F' or k=='Fn') else 'K')+':'+k for k in keys}
 d.update({k:'K:'+k for k in alpha.LABELS})
 d['Space']='K:plain'
 def put(seq):
  for p in seq.split():
   code,col,art=p.split(':')
   d[code]=col+':'+art
 if i==1:
  put('Escape:G:power Tab:G:tab CapsLock:C:printer Enter:G:glove Backspace:C:back ControlLeft:C:push MetaLeft:T:drive AltLeft:D:rec125 AltRight:B:drive Fn:G:rec125')
  put('ArrowLeft:L:grid ArrowUp:C:grid ArrowDown:M:grid ArrowRight:K:grid')
 if i==2:
  put('Escape:A:hx Delete:B:power Home:A:power PageUp:A:cass PageDown:A:rc Tab:B:tab CapsLock:A:printer Enter:A:glove ShiftLeft:B:computer Backspace:A:back ControlLeft:A:drive MetaLeft:B:push AltLeft:A:rec125 AltRight:B:rec125 Fn:A:push')
 if i==3:
  put('Escape:D:hx Delete:C:rec Home:D:power PageUp:D:cass PageDown:D:rc Tab:C:tab CapsLock:D:printer Enter:C:speaker ShiftLeft:C:computer Backspace:D:back ControlLeft:C:push MetaLeft:D:drive AltLeft:C:rec125 AltRight:D:rec125 Fn:C:drive')
 if i==4:
  put('Escape:G:hx Delete:G:rec Home:G:power PageUp:G:cass PageDown:G:rc Tab:G:tab CapsLock:T:printer Enter:G:glove Backspace:T:back ShiftLeft:G:computer ControlLeft:T:push MetaLeft:G:drive AltLeft:T:rec125 AltRight:G:rec125 Fn:G:push')
 if i==5:
  put('Escape:T:power Tab:C:tab CapsLock:G:printer Enter:G:speaker Backspace:G:back ControlLeft:C:push MetaLeft:T:drive AltLeft:G:rec125 AltRight:T:rec125 Fn:T:push')
  put('F1:L:grid F2:L:grid F3:K:grid F4:K:grid Delete:A:grid Home:C:grid PageUp:C:grid PageDown:M:grid ArrowLeft:L:grid ArrowUp:A:grid ArrowDown:C:grid ArrowRight:K:grid')
 fits[f'{i:02d}']=d
assert len(alpha.LABELS)==47
def base(code,u):
 a=1+1.53*(u-1)
 ink='#ffffff'
 def txt(s,left,top,h):
  d,w,b=press.glyph(s,'Arial',True)
  h=min(h,810*a*b/w)
  return press.g(press.p(d,ink),f'translate({left/a:g} {top:g}) scale({h/b/a:g} {h/b:g})')
 if code=='plain':return ''
 if code=='grid':return ''.join(press.circle(165+167*x,130+y*134,57,ink) for y in range(5) for x in range(5))
 arr=press.p('M-220 0 L-22 -96 -34 -31 209 -31 209 31 -34 31 -22 96 Z',ink)
 if code in arrows:return press.g(arr,f'translate(500 420) scale(1.12 .91) rotate({arrows.index(code)*90})')
 if code.startswith('Shift'):
  sym=press.p('M110 392L230 249 351 392H287V498H173V392ZM171 365H209V468H252V365H290L230 295Z',ink)
  return press.g(sym,f'scale({1/a} 1)')+txt('Shift',401,305,160)
 if code in ('Enter','Backspace'):
  return press.g(arr,f'translate({320/a} 380) scale({1/a} 1)')+txt(code,565,310,143)
 label={'Escape':'Esc','ControlLeft':'Ctrl','MetaLeft':'Win','AltLeft':'Alt','AltRight':'Alt','PageDown':'PgDn','PageUp':'PgUp','CapsLock':'Caps Lock','Tab':'Tab'}.get(code,code)
 if code=='Tab':return txt('Tab',127,230,138)+press.g(arr,'translate(201 516) scale(.54 .85)')
 return txt(label,115,276 if code!='CapsLock' else 427,166 if len(label)<4 else 147)
designs={}
def cap(code,spec):
 col,icon=spec.split(':')
 k=keys[code]
 u=k['w']
 novkey=icon in nov.UNITS
 if novkey: assert u==nov.UNITS[icon], (code,icon,u)
 section='ALPHA-LED' if code in alpha.LABELS or code=='Space' else 'NOV-'+('AB' if col in 'AB' else 'CD' if col in 'CD' else 'GT') if novkey else 'LED-22' if icon=='grid' else 'BASE-LED'
 led=code in alpha.WINDOWS or icon=='grid' or icon=='CapsLock'
 label=f"{col}-{icon}-R{k['row']}-{str(u).replace('.','_')}"
 if label not in designs:
  if section=='ALPHA-LED' and icon!='plain': art=alpha.top(code,'#ffffff')
  elif novkey:art=nov.top(icon,'#ffffff')
  else:art=base(icon,u)
  front=nov.front(icon,'#ffffff') if novkey else ''
  rec=dict(id=label,row=k['row'],w=u,h=1,color=col,section=section,icon=icon,shape=k['shape'],led=led,ink='red' if col=='B' else 'hazel' if col=='D' else 'chalk',process=('screen' if section in ['ALPHA-LED','LED-22'] else 'double-shot') if art else 'plain')
  for sub,body in [('art',art),('front',front)]:
   if body:
    path=f'{sub}/{label}.svg'
    rec[sub]=path
    (J/'2d'/path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" preserveAspectRatio="none">{body}</svg>','utf8')
  if art:
   mask=f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(550*(1+1.55*(u-1)))}" height="800" viewBox="0 0 1000 1000" preserveAspectRatio="none"><rect width="1000" height="1000" fill="#000"/><g transform="translate(50 20) scale(.9 .68)">{art}</g><g transform="translate(50 738) scale(.9 .22)">{front}</g></svg>'
   (X/'mask'/(label+'.svg')).write_text(mask,'utf8')
  designs[label]=rec
 return label
mapping={v:{k:cap(k,spec) for k,spec in d.items()} for v,d in fits.items()}
fixed=sorted(set(alpha.LABELS)|{'Space'})
assert all(len(set(m[k] for m in mapping.values()))==1 for k in fixed)
doc={'id':'GLOVE-HX20','name':'GLOVE × Domikey HX-20 R2 · EVO75 LED','artRoot':'2d','originals':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (J/'originals').iterdir()},'colorCodes':dict(L='smoke',K='espresso',M='taupe',A='oxide red',B='ivory/red',C='camel',D='ivory/brown',G='translucent red',T='warm graphite'),'keys':list(designs.values()),'fixed':fixed,'variants':dict(zip(mapping,names)),'layouts':mapping,'positions':{k:{s:v[s] for s in ('x','y','line','w','row')} for k,v in keys.items()}}
dump(J/'kit.json',doc);dump(O/'layouts.json',doc)
def raster(label):
 f=X/'mask'/(label+'.svg')
 if f.exists():subprocess.run([str(K/'vendor/resvg/resvg.exe'),'--skip-system-fonts',str(f),str(f.with_suffix('.png'))],check=True)
with ThreadPoolExecutor(8) as p:list(p.map(raster,designs))
print(len(designs), 'unique surface/shape designs', len(fixed),'fixed')
for v,m in mapping.items():print(v,sum(designs[d]['led'] for d in m.values()),'windows',sum(designs[d]['section'].startswith('NOV') for d in m.values()),'nov')
