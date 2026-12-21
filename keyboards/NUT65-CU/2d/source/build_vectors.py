"""Compile the measured CU key positions and drawn outlines into scalable SVG.

The VIA export provides the switch grid. Face proportions come from a
calibrated photo, and explicit vector paths provide the artwork. No reference
photograph, bitmap or installed font is read by this compiler.
"""
import argparse
import sys
import json
import math
import random
import re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
CAP_SOURCE = ROOT.parents[3] / 'keycaps/NUT65-CU-Owner-Set/2d'
sys.path.insert(0, str(ROOT.parents[4]/'tools'))
from keyboard_assets import vector_package_info
W, H, N = 1502, 490, 7
UNIT, ROW, LEFT, TOP = 90, 84, 31, 27
SCALE = UNIT / 19.05
CAM = math.acos(ROW/UNIT)
TRAVEL = 3.6*SCALE*math.sin(CAM)
CHERRY_DEPTH = (9.2, 6.85, 5.95, 6.75, 6.75)
CHERRY_TILT = (0, 2.5, 5, 11.5, 11.5)
COLORS = {
    'porcelain': '#f1f0e7', 'mist': '#c9dde1', 'berry': '#d5465b',
    'rose': '#df5266', 'wine': '#bd354b', 'navy': '#778aa5',
    'deepnavy':'#687e9c'
}
RIGHT = ['Insert','Delete','PageUp','PageDown']
SVGURL='http://www.w3.org/2000/svg'
XLINK='http://www.w3.org/1999/xlink'


def num(x): return f'{x:.3f}'.rstrip('0').rstrip('.')
def use(name): return f'<use href="#{name}" xlink:href="#{name}"/>'
AMBER = '#ffb643'
ACTIVE_INK = '#652735'
IDLE_ALPHA = .55
TONE_COLORS = {
    'mist': '#7893a3', 'porcelain': '#a29d90', 'berry': '#902b43',
    'rose': '#9e3049', 'wine': '#82283e', 'navy': '#4d607d', 'deepnavy': '#435774'
}
TONE_SHELL = .53
FEEDBACK_MODES = ('tone', 'color', 'opacity')

def blend(start, end, amount):
    rgb = [round(int(start[i:i+2],16)*(1-amount) + int(end[i:i+2],16)*amount)
           for i in (1,3,5)]
    return '#' + ''.join(f'{v:02x}' for v in rgb)

def feedback_mix(frame):
    # Give short taps visible colour before the switch reaches full travel.
    return 1-(1-frame/(N-1))**1.65

def rect(x,y,w,h,r,fill,extra=''):
    return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{num(r)}" fill="{fill}" {extra}/>'

def path(d, fill, extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'

def gradient(id_, attrs, stops):
    return '<linearGradient id="'+id_+'" '+attrs+'>'+''.join(f'<stop offset="{num(pos)}" stop-color="{col}" stop-opacity="{num(op)}"/>' for pos,col,op in stops)+'</linearGradient>'

def grad(name): return 'url(#'+name+')'
HORIZ='x1="0" y1="0" x2="1" y2="0"'
VERT='x1="0" y1="0" x2="0" y2="1"'

def materials():
    # View-space lighting is anchored to the case, including the Fn blocker.
    metal_axis='gradientUnits="userSpaceOnUse" x1="5" y1="100" x2="1480" y2="412"'
    defs=[gradient('metal',metal_axis,[(0,'#d13548',1),(.09,'#e34856',1),
              (.22,'#ed5a64',1),(.32,'#e64452',1),(.46,'#cb273d',1),
              (.65,'#bd2037',1),(.81,'#d33549',1),(.91,'#e44b5a',1),(1,'#bc263e',1)]),
          gradient('metal-front',VERT,[(0,'#c33548',1),(.86,'#c63246',1),
              (.966,'#da4a58',1),(.982,'#a5253d',1),(1,'#741b30',1)]),
          gradient('face-reflection',HORIZ,[(0,'#982139',1),(.16,'#ed5e69',1),
              (.28,'#ffa19b',1),(.42,'#d94456',1),(.65,'#8c1d35',1),
              (.81,'#cf3c52',1),(.91,'#f17679',1),(1,'#af3044',1)]),
          gradient('rim-reflection',metal_axis,[(0,'#ffd0c1',1),(.18,'#fff0db',1),
              (.32,'#ffac9e',1),(.53,'#bc3b50',1),(.68,'#f16b76',1),(.87,'#ffb4ab',1),(1,'#992138',1)]),
          gradient('cap-scoop',HORIZ,[(0,'#fff9e9',.18),(.075,'#fffaf1',.12),(.22,'#fffaf1',.04),
              (.47,'#405364',.025),(.72,'#405364',.044),(.91,'#e3f2f5',.045),(1,'#edf7ff',.10)]),
          gradient('top-glance',VERT,[(0,'#fff8e9',.23),(.06,'#fffaf1',.11),(.31,'#fffaf1',.032),
              (.73,'#313a4a',.016),(.96,'#313a4a',.043),(1,'#f6e8db',.07)]),
          # Broad diffuse reflections retain the underlying plastic pigment:
          # the cream/blue split and animated amber use the same lighting.
          gradient('shell-rear-pale',VERT,[(0,'#b29878',.13),(.30,'#a78e70',.17),
              (.74,'#a0886e',.21),(1,'#957c68',.22)]),
          gradient('shell-rear-split',VERT,[(0,'#f3e3c7',.13),(.36,'#e5d6c1',.13),
              (.74,'#cec0a8',.15),(1,'#c4b69f',.15)]),
          gradient('shell-rear-accent',VERT,[(0,'#ffebcc',.21),(.34,'#f9e3cc',.24),
              (.72,'#f1d5bb',.17),(1,'#e5bbaa',.15)]),
          gradient('shell-left',HORIZ,[(0,'#4a382c',.32),(.25,'#5c4637',.29),
              (.76,'#795e4d',.24),(1,'#866c55',.22)]),
          gradient('shell-right',HORIZ,[(0,'#233549',.38),(.33,'#1c3147',.43),
              (.76,'#182d42',.46),(1,'#2b4051',.41)]),
          gradient('shell-front-pale',VERT,[(0,'#382a31',.55),(.28,'#30252d',.58),
              (.67,'#251e27',.64),(.84,'#40303a',.60),(1,'#30232b',.66)]),
          gradient('shell-front-accent',VERT,[(0,'#2e1722',.61),(.28,'#28151e',.66),
              (.67,'#1e111b',.70),(.84,'#351d27',.66),(1,'#24141d',.73)])]
    rng=random.Random(32)
    flecks=''.join(f'<circle cx="{num(rng.uniform(0,31))}" cy="{num(rng.uniform(0,31))}" r="{num(rng.uniform(.19,.48))}" fill="{c}" opacity="{o}"/>' for c,o in [('#fff3e5',.09),('#481e35',.076)]*44)
    defs.append('<pattern id="satin-grain" width="31" height="31" patternUnits="userSpaceOnUse">'+flecks+'</pattern>')
    defs.append('<filter id="rounded-junction" x="-15%" y="-18%" width="130%" height="136%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.25"/></filter>')
    for f in range(N):
        mix=feedback_mix(f)
        # Fixed to the mould so the two plastics meet at the same X on every face.
        for part,amount in [('split',mix),('tone-face-split',mix),('tone-shell-split',mix*TONE_SHELL)]:
            stops=[]
            for t,name in [(0,'porcelain'),(.462,'porcelain'),(.463,'mist'),(1,'mist')]:
                target=AMBER if part=='split' else TONE_COLORS[name]
                stops.append((t,blend(COLORS[name],target,amount),1))
            defs.append(gradient(f'{part}-{f}','gradientUnits="userSpaceOnUse" x1="0" x2="562" y1="0" y2="0"',stops))
    return ''.join(defs)

def frame_art():
    out=[]
    for box,rad,color in [((6,12,W-12,H-18),18,'#50202c'),((7,9,W-14,H-17),17,grad('metal-front')),
                          ((7.2,8.5,W-14.4,H-21),16,grad('face-reflection')),
                          ((7.4,6,W-14.8,H-20),16,grad('rim-reflection')),
                          ((9,7.7,W-18,H-24.1),14.5,grad('metal'))]:
        out.append(rect(*box,rad,color))
    out.append(rect(9,7.7,W-18,H-24.1,14.5,grad('satin-grain')))
    out.append(path('M 8.6 250 V 22.5 Q 8.6 7 24 7 H 1464','none',
                    'stroke="url(#rim-reflection)" stroke-width="1.3" stroke-linecap="round"'))
    out.append(path('M 16 467 Q 19 473.5 28 474 H 1473 Q 1485 474 1491 465','none',
                    'stroke="url(#face-reflection)" stroke-width="1.5" stroke-linecap="round"'))
    plate_x,plate_y=LEFT-2.4,TOP-2.4
    out.append(rect(plate_x-.5,plate_y-.3,16*UNIT+5.8,ROW*5+5.9,6.1,grad('rim-reflection')))
    out.append(rect(plate_x,plate_y,16*UNIT+4.8,ROW*5+5.0,5.6,'#8c2537'))
    out.append(rect(plate_x+.9,plate_y+1.4,16*UNIT+3.0,ROW*5+2.4,4.8,'#272a32'))
    out.append(rect(plate_x+1.7,plate_y+2.5,16*UNIT+1.4,ROW*5-.1,4.2,'#20252d'))
    # The case rises through the half-unit gap beside Fn. Use the same metal
    # family with a narrow vertical edge bevel as in the reference photograph.
    bx=LEFT+12.5*UNIT
    blocker=rect(bx+1.2,TOP+4*ROW+1,UNIT*.5-2.4,ROW+3.5,2.3,'#b8354a')
    blocker+=rect(bx+2.6,TOP+4*ROW+2.2,UNIT*.5-5.2,ROW+2.6,1.8,grad('metal'))
    blocker+=path(f'M {bx+3.1} {TOP+5*ROW:.2f} V {TOP+4*ROW+4:.2f} Q {bx+3.1} {TOP+4*ROW+2:.2f} {bx+5.5} {TOP+4*ROW+2:.2f} H {bx+41}','none','stroke="#f39899" stroke-opacity=".68" stroke-width=".85"')
    # A real hole in the case geometry lets the desktop or page show through.
    ring='M0 0 H1502 V490 H0 Z M 36 26.1 H1466 Q1472 26.1 1472 32 V444 Q1472 448.5 1467 448.5 H35 Q29.4 448.5 29.4 443 V32 Q29.4 26.1 36 26.1 Z'
    clip=f'<clipPath id="case-ring"><path d="{ring}" clip-rule="evenodd" fill-rule="evenodd"/></clipPath>'
    return (clip+'<g id="metalbody">'+''.join(out)+'</g><g id="split-blocker">'+blocker+'</g>'
            +'<g id="cu-case-dark">'+use('metalbody')+use('split-blocker')+'</g>'
            +'<g id="cu-case-clear"><g clip-path="url(#case-ring)">'+use('metalbody')+'</g>'+use('split-blocker')+'</g>')

def color_of(code,row):
    if code=='Space': return 'split'
    if code=='Escape': return 'rose'
    if code in ('Enter','Fn'): return 'berry'
    if code in ('PageUp','Unidentified'): return 'wine'
    if code in ('ScrollLock','PageDown'): return 'navy'
    if code=='ArrowRight': return 'deepnavy'
    if code in ('Backspace','ShiftLeft','ShiftRight','ArrowLeft','ArrowDown','ArrowUp','Tab','ControlLeft','MetaLeft','AltLeft','AltRight'):
        return 'porcelain'
    if row==1: return 'mist' if code=='Backslash' else 'porcelain'
    return 'mist'

def make_key(k,frame):
    code,w,row=k['code'],k['w'],k['row']
    p=frame/(N-1)
    base_z=CHERRY_DEPTH[row]
    wall=12.4+(base_z-5.95)*1.06+CHERRY_TILT[row]*.13
    front=ROW-1.65
    face_front=front-wall+TRAVEL*p
    face_top=face_front-k['topHeight']
    inset=(w-k['topWidth'])/2+.3*p
    tx,ty,tw,th=inset,face_top,w-inset*2,k['topHeight']
    # The shell footprint is fixed; the calibrated crown and print travel together.
    by=1.85
    l,r=1.45,w-1.45
    x0,x1,y0,y1=tx,tx+tw,ty,ty+th
    n=num
    sid=f'{code}-{frame}'
    body_w=r-l
    outer_radius, face_radius=5.35,6.15
    silhouette=rect(l,by,body_w,front-by,outer_radius,'inherit',f'id="mould-base-{sid}"')
    local_defs=f'<clipPath id="outline-{sid}">'+rect(l,by,body_w,front-by,outer_radius,'white')+'</clipPath>'
    # In plan view the four tapered walls meet on a diagonal at each corner.
    # Let their lighting blend over the mould radius. The outer contour and
    # the top face remain sharp because they are drawn outside this filter.
    extra=4
    a,b=l-extra,r+extra
    far,near=by-extra,front+extra
    il,ir=x0+4,x1-4
    back,shoulder=y0+3,y1-3
    pigment=color_of(k['cap'],row)
    material='pale' if pigment in ('porcelain','mist','split') else 'accent'
    # The pale-blue part of the long spacebar receives the same broad rear
    # reflection as its cream end without flattening their painted division.
    rear_light='shell-rear-split' if pigment=='split' else 'shell-rear-'+material
    walls = [
        ('rear', rear_light, [(a,far),(b,far),(ir,back),(il,back)]),
        ('left', 'shell-left', [(a,far),(il,back),(il,shoulder),(a,near)]),
        ('right', 'shell-right', [(ir,back),(b,far),(b,near),(ir,shoulder)]),
        ('front', 'shell-front-'+material, [(il,shoulder),(ir,shoulder),(b,near),(a,near)]),
    ]
    planes=[]
    for side,paint,vertices in walls:
        d='M '+' L '.join(f'{n(px)} {n(py)}' for px,py in vertices)+' Z'
        planes.append(path(d,grad(paint),f'id="wall-{side}-{sid}"'))
    light='<g filter="url(#rounded-junction)">'+''.join(planes)+'</g>'
    body=silhouette+f'<g id="mould-walls-{sid}" clip-path="url(#outline-{sid})">'+light+'</g>'
    # Clip the base and both matte reflections together to create a single
    # antialiased strike edge. The shoulder carries no blur or outline.
    local_defs+=f'<clipPath id="strike-{sid}">'+rect(x0,y0,tw,th,face_radius,'white')+'</clipPath>'
    face=''.join(rect(x0,y0,tw,th,0,fill) for fill in ('inherit',grad('cap-scoop'),grad('top-glance')))
    body+=f'<g id="mould-face-{sid}" clip-path="url(#strike-{sid})">'+face+'</g>'
    scalex,scaley=tw/(100*k['u']),th/100
    body+=f'<g id="mould-print-{sid}" transform="translate({n(x0)} {n(y0)}) scale({scalex:.7f} {scaley:.7f})">'+use('print-'+code)+'</g>'
    return local_defs+f'<g id="pose-{sid}">'+body+'</g>'

def compile_vectors(design,motifs,legends,dest):
    keys=design['keys']
    defs=[materials(),frame_art()]
    inks={}
    for k in keys:
        code, cap=k['code'], k['cap']
        if cap not in motifs and cap not in legends:
            raise ValueError('No vector artwork for '+cap)
        label=legends.get(cap,'')
        colors=set(re.findall(r'fill="(#[0-9A-Fa-f]{6})"',label))
        if len(colors)>1:
            raise ValueError(f'Multiple legend inks on {cap}')
        ink=next(iter(colors),'#913449')
        inks[code]=ink
        label=label.replace(f'fill="{ink}"','fill="currentColor"')
        defs.append(f'<g id="print-{code}">'+motifs.get(cap,'')+label+'</g>')
        defs.extend(make_key(k,f) for f in range(N))
    lib='<defs>'+''.join(defs)+'</defs>'
    def instance(k,f,mode):
        code=k['code']
        sid=f'{code}-{f}'
        palette=color_of(k['cap'],k['row'])
        if mode=='tone' and f:
            strength=feedback_mix(f)
            if palette=='split':
                shell=grad('tone-shell-split-'+str(f))
                face=grad('tone-face-split-'+str(f))
            else:
                shell=blend(COLORS[palette],TONE_COLORS[palette],strength*TONE_SHELL)
                face=blend(COLORS[palette],TONE_COLORS[palette],strength)
            ink_target={'split':'#572d36','porcelain':'#572d36','mist':'#462638'}.get(palette,'#fff0dd')
            ink=blend(inks[code],ink_target,strength)
            return (f'<g fill="{shell}">'+use('mould-base-'+sid)+use('mould-walls-'+sid)+'</g>'
                    +f'<g fill="{face}">'+use('mould-face-'+sid)+'</g>'
                    +f'<g color="{ink}">'+use('mould-print-'+sid)+'</g>')
        mix=feedback_mix(f) if mode=='color' else 0
        alpha=IDLE_ALPHA+(1-IDLE_ALPHA)*feedback_mix(f) if mode=='opacity' else 1
        pigment=(grad('split-'+str(f if mode=='color' else 0)) if palette=='split'
                 else blend(COLORS[palette],AMBER,mix))
        ink=blend(inks[code],ACTIVE_INK,mix)
        return f'<g fill="{pigment}" color="{ink}" opacity="{num(alpha)}">'+use('pose-'+sid)+'</g>'
    def at(k): return f'translate({k["x"]} {k["y"]})'
    def root(h,inside):
        return f'<svg xmlns="{SVGURL}" xmlns:xlink="{XLINK}" width="{W}" height="{h}" viewBox="0 0 {W} {h}" preserveAspectRatio="none">'+lib+inside+'</svg>'
    stage=['<g data-gap="clear">'+use('cu-case-clear')+'</g><g data-gap="dark" display="none">'+use('cu-case-dark')+'</g>']
    for k in keys:
        poses=[]
        for f in range(N):
            modes=[]
            for mode in FEEDBACK_MODES:
                visibility='' if mode=='tone' else ' display="none"'
                modes.append(f'<g data-feedback="{mode}"{visibility}>'+instance(k,f,mode)+'</g>')
            hidden=' display="none"' if f else ''
            poses.append(f'<g data-frame="{f}"{hidden}>'+''.join(modes)+'</g>')
        stage.append(f'<g data-key="{k["code"]}" transform="{at(k)}">'+''.join(poses)+'</g>')
    def atlas(gap,mode):
        stages=[]
        for f in range(N):
            over=use('cu-case-'+gap)+''.join(f'<g transform="{at(k)}">'+instance(k,f,mode)+'</g>' for k in keys)
            stages.append(f'<g transform="translate(0 {H*f})">{over}</g>')
        return root(N*H,''.join(stages))
    files=[('keyboard.svg',root(H,''.join(stage)))]
    for gap,gap_tag in [('clear',''),('dark','-dark')]:
        for mode,mode_tag in [('color',''),('tone','-tone'),('opacity','-opacity')]:
            files.append((f'atlas{gap_tag}{mode_tag}.svg',atlas(gap,mode)))
    dest.mkdir(parents=True,exist_ok=True)
    for filename,svg in files:
        node=ET.fromstring(svg)
        if any(n.tag.split('}')[-1] in ('image','text','script','foreignObject') for n in node.iter()):
            raise ValueError('Non-vector element in artwork')
        (dest/filename).write_text(svg,encoding='utf8')
    report={'width':W,'height':H,'frames':N,'keys':[{n:k[n] for n in ('code','x','y','w','h','matrix','u')} for k in keys]}
    (dest/'layout.json').write_text(json.dumps(report,separators=(',',':')),encoding='utf8')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--inputs',type=Path,default=ROOT)
    p.add_argument('--assets',type=Path,required=True)
    args=p.parse_args()
    def get(file):
        path = args.inputs/file
        if not path.is_file() and file in ('motifs.json','legends.json'):
            path = CAP_SOURCE/file
        return json.loads(path.read_text(encoding='utf-8-sig'))
    compile_vectors(get('design.json'),get('motifs.json'),get('legends.json'),args.assets)
    vector_package_info(ROOT.parents[1], 'owner-cherry', args.inputs, args.assets, CAP_SOURCE)
    print('Wrote the interactive vector keyboard, six feedback atlases and physical layout.')

if __name__=='__main__': main()

