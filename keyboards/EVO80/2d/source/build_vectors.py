"""Draw the owner's red F13 EVO80 with independent seven-frame key travel.

The switch rectangles and photo-matched cap colours live in layout_source.json.
glyphs.json contains outlines from the Bitstream Vera Sans Bold font, scaled to
100 units per em (see licenses/Bitstream-Vera.txt). Rendering uses no installed fonts.
"""
import argparse
import json
import math
import random
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent
CAP_SOURCE = ROOT.parents[3] / 'keycaps/EVO80-Owner-Mix/2d'
sys.path.insert(0, str(ROOT.parents[4]/'tools'))
from keyboard_assets import vector_package_info
sys.path.insert(0, str(CAP_SOURCE))
from motifs import modifier_icon, motif
FRAMES = 7
MODES = ('tone', 'color', 'opacity')
CAPS = {
    # Idle face, pressed face and idle ink.
    'ivory': ('#e2e6d7', '#929c96', '#922e27'),
    'blush': ('#f3e7de', '#ad9290', '#943327'),
    'taupe': ('#c5bda2', '#827868', '#fff2d9'),
    'red': ('#cf3234', '#90212e', '#faebd4'),
    'slate': ('#53616b', '#303e4a', '#eee9d9'),
    'paleSlate': ('#9faaa9', '#64727b', '#fff0d9'),
    'gold': ('#cfb172', '#9c794c', '#372d25'),
}


def n(value):
    return f'{value:.2f}'.rstrip('0').rstrip('.') or '0'


def use(name):
    return f'<use xlink:href="#{name}"/>'


def path(d, fill, extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def rect(x, y, w, h, r, fill, extra=''):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="{fill}" {extra}/>'


def grad(id_, axis, stops):
    return f'<linearGradient id="{id_}" {axis}>' + ''.join(
        f'<stop offset="{n(offset)}" stop-color="{color}" stop-opacity="{n(alpha)}"/>'
        for offset, color, alpha in stops) + '</linearGradient>'


def rounded(points, radius):
    """Round both the external and recessed corners of a clockwise polygon."""
    def inset(a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        distance = math.hypot(dx, dy)
        ratio = min(radius / distance, .45)
        return a[0] + dx * ratio, a[1] + dy * ratio
    def fmt(p):
        return ' '.join(n(a) for a in p)
    pieces = []
    for i, p in enumerate(points):
        before = inset(p, points[i-1])
        after = inset(p, points[(i+1) % len(points)])
        pieces.extend([('M' if i == 0 else 'L') + fmt(before), 'Q' + fmt(p) + ' ' + fmt(after)])
    return ''.join(pieces) + 'Z'


def box(x, y, w, h):
    return [(x,y), (x+w,y), (x+w,y+h), (x,y+h)]


def bounds(keys, margin=0):
    x = min(k['x'] for k in keys) - margin
    y = min(k['y'] for k in keys) - margin
    r = max(k['x']+k['w'] for k in keys) + margin
    b = max(k['y']+k['h'] for k in keys) + margin
    return x, y, r-x, b-y


def materials():
    horizontal = 'x1="0" x2="1" y1="0" y2="0"'
    vertical = 'x1="0" x2="0" y1="0" y2="1"'
    diagonal = 'x1="0" y1=".7" x2="1" y2=".3"'
    gradients = [
        grad('case-red', diagonal, [(0,'#c3242b',1),(.13,'#e92931',1),(.31,'#f34c48',1),
             (.52,'#fa6b57',1),(.69,'#f2473c',1),(.86,'#ea2b35',1),(1,'#d91c35',1)]),
        grad('bottom-bevel', vertical, [(0,'#bb1726',1),(.94,'#b5212e',1),(.969,'#a11b27',1),
             (.988,'#792029',1),(1,'#4e1a22',1)]),
        grad('gold-badge', diagonal, [(0,'#a17938',1),(.13,'#fff0b3',1),(.34,'#e6c77e',1),
             (.58,'#fbe5a3',1),(.72,'#a98c48',1),(.78,'#fff0bd',1),(1,'#d2b46c',1)]),
        grad('gilt-rear', vertical, [(0,'#fff2ac',.87),(.48,'#c09539',.71),(1,'#f2c962',.84)]),
        grad('gilt-left', diagonal, [(0,'#7d5c23',.86),(.32,'#ffe5a0',.95),(.52,'#e9ba52',.88),(1,'#967126',.93)]),
        grad('gilt-right', vertical, [(0,'#fff1b1',.91),(.26,'#d7a942',.9),(.64,'#7f581e',.92),(1,'#bd903d',.78)]),
        grad('gilt-front', vertical, [(0,'#70501d',.93),(.31,'#a0782e',.89),(.79,'#d2a543',.84),(1,'#e9be61',.9)]),
        # These translucent lights act on the cap's current pigment, including
        # the intermediate amber/pressed colours. The near-black shadow tints
        # retain the local dye instead of covering every material with gray.
        grad('wall-rear', vertical, [(0,'#ffe3b0',.26),(.35,'#ffefd0',.34),
             (.72,'#ffe9c6',.22),(1,'#f8dfba',.18)]),
        grad('pale-rear', vertical, [(0,'#74562b',.16),(.35,'#8b6938',.17),
             (.72,'#8c6b42',.20),(1,'#8c6740',.22)]),
        grad('wall-left', horizontal, [(0,'#382416',.32),(.32,'#503422',.28),
             (.77,'#65422b',.22),(1,'#785138',.20)]),
        grad('wall-right', horizontal, [(0,'#19334b',.35),(.28,'#102940',.42),
             (.74,'#0c223a',.46),(1,'#152b43',.40)]),
        grad('wall-front', vertical, [(0,'#220e13',.63),(.24,'#1b0910',.68),
             (.64,'#17090d',.72),(.83,'#251015',.68),(1,'#190b0e',.76)]),
        grad('pale-front', vertical, [(0,'#302023',.52),(.24,'#28191d',.57),
             (.64,'#23161a',.62),(.83,'#372426',.57),(1,'#21181a',.66)]),
        grad('pearl-face', horizontal, [(0,'#fffde9',.28),(.10,'#fff9e4',.26),(.24,'#ffffff',.12),
             (.47,'#272538',.027),(.73,'#392539',.095),(.89,'#fff2d7',.085),(1,'#fff6e1',.23)]),
        grad('matte-face', horizontal, [(0,'#f5f5e5',.10),(.4,'#f4f2e2',.04),(.78,'#8e9582',.05),(1,'#edefdf',.05)]),
        grad('red-lacquer', diagonal, [(0,'#ffbc9a',.11),(.16,'#ffd2b2',.20),(.32,'#fba6a4',.08),
             (.50,'#5d1838',.08),(.70,'#862230',.09),(.91,'#ff997b',.12),(1,'#ffb4a4',.11)]),
        grad('metal-top', vertical, [(0,'#ffe6c1',.24),(.09,'#fff1cf',.11),(.36,'#fff4e0',.035),
             (.74,'#312332',.05),(.94,'#3d2f3f',.075),(1,'#fff2d5',.17)]),
        grad('soft-top', vertical, [(0,'#fffbe7',.15),(.13,'#fffce9',.06),
             (.73,'#544451',.012),(.95,'#34343f',.04),(1,'#f6eed8',.10)])]
    # A small bevel softens the junction while keeping the four slopes distinct.
    gradients.append('<filter id="mould-round" x="-15%" y="-28%" width="130%" height="156%" '
                     'color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.2"/></filter>')
    rng = random.Random(80)
    # Individual flecks stay smaller than a legend stroke; broad gradients carry the finish at pet sizes.
    for name, size, count, opacity in [('anodize', 29, 135, .35), ('paint', 19, 65, .145)]:
        specks = []
        for i in range(count):
            x,y = rng.random()*size,rng.random()*size
            radius = rng.uniform(.13,.44)
            color = '#ffe0b2' if i%3 else '#4a222c'
            specks.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(radius)}" fill="{color}" opacity="{n(rng.uniform(.35,1)*opacity)}"/>')
        gradients.append(f'<pattern id="{name}" patternUnits="userSpaceOnUse" width="{size}" height="{size}">'+''.join(specks)+'</pattern>')
    return ''.join(gradients)


def make_case(design):
    keys = design['keys']
    W, H = design['width'], design['height']
    by_code = {k['code']:k for k in keys}
    function_row = sorted((k for k in keys if k['y']==min(a['y'] for a in keys)), key=lambda k:k['x'])
    groups = []
    for k in function_row:
        if not groups or k['x']-groups[-1][-1]['x']-groups[-1][-1]['w'] > 3:
            groups.append([])
        groups[-1].append(k)
    nav = [by_code[c] for c in ('Insert','Home','PageUp','Delete','End','PageDown')]
    nx,ny,nw,nh = bounds(nav,.6)
    main = [k for k in keys if k['x']<nx and k['y']>function_row[0]['y']]
    holes = [rounded(box(*bounds(g,.65)),3.5) for g in groups+[main]]
    badge_height = 24
    holes.append(rounded(box(nx,ny,nw,nh+badge_height),4))
    up = by_code['ArrowUp']
    ax, ay, aw, ah = bounds([by_code[c] for c in ('ArrowLeft','ArrowDown','ArrowRight')],.65)
    ux,uy,uw,uh = bounds([up],.65)
    holes.append(rounded([(ax,ay),(ux,ay),(ux,uy),(ux+uw,uy),(ux+uw,ay),(ax+aw,ay),
                          (ax+aw,ay+ah),(ax,ay+ah)],3.5))
    apertures = ' '.join(holes)
    def ring(x,y,w,h,r,material):
        return path(rounded(box(x,y,w,h),r)+' '+apertures,material,'fill-rule="evenodd"')
    shell = ring(1.4,3.2,W-2.8,H-4.4,14,'url(#bottom-bevel)')
    shell += ring(1.6,1,W-3.2,H-7.5,13,'url(#case-red)')
    shell += ring(1.6,1,W-3.2,H-7.5,13,'url(#anodize)')
    shell += path(f'M5 28V16Q5 4 17 3H{W-20}', 'none','stroke="#ff9381" stroke-width="1.15" stroke-opacity=".57"')
    shell += path(apertures,'none','stroke="#8a222c" stroke-width="2.2"')
    y = ny+nh
    badge = rect(nx+1.2,y,nw-2.4,badge_height-1.2,4.5,'#473329')
    badge += rect(nx+2.4,y+1.6,nw-4.8,badge_height-4.2,4.1,'url(#gold-badge)')
    badge += path(f'M{n(nx+4)} {n(y+3)} H{n(nx+nw*.61)} Q{n(nx+nw*.68)} {n(y+3)} {n(nx+nw*.75)} {n(y+12)} L{n(nx+nw*.86)} {n(y+20)} L{n(nx+nw*.76)} {n(y+4)} H{n(nx+nw-4)}',
                  'none','stroke="#755e38" stroke-width="1.7" stroke-linejoin="round"')
    badge += rect(nx+nw*.075,y+7.1,nw*.192,6.5,3,'#716b4e')
    badge += rect(nx+nw*.078,y+8,nw*.184,4.6,2.2,'#16edeb')
    badge += rect(nx+nw*.865,y+5.8,nw*.061,11.5,2.2,'#5a5680')
    badge += rect(nx+nw*.869,y+6.5,nw*.053,9.9,1.8,'#8b76ef')
    return ('<g id="evo-body">'+shell+badge+'</g><g id="evo-dark">'+path(apertures,'#231d22')+
            use('evo-body')+'</g><g id="evo-clear">'+use('evo-body')+'</g>')


def print_text(text, x, baseline, size, max_width, glyphs):
    advance = sum(glyphs[c][0] for c in text)
    if not advance:
        return ''
    sx = min(size/100,max_width/advance)
    at = 0
    content = []
    for c in text:
        if glyphs[c][1]:
            content.append(f'<g transform="translate({n(at)} 0)">'+use('letter-'+str(ord(c)))+'</g>')
        at += glyphs[c][0]
    return f'<g fill="currentColor" transform="translate({n(x)} {n(baseline)}) scale({sx:.5f} {size/100:.5f})">'+''.join(content)+'</g>'


def legend(k, aspect, glyphs):
    code = k['code']
    art = motif(code,aspect)
    if art is not None:
        return art
    W = 100*aspect
    if code.startswith('Arrow'):
        angle = {'Left':180,'Right':0,'Up':-90,'Down':90}[code[5:]]
        arrow = path('M-18 -1.9H8L5 -8L22 0L5 8L8 1.9H-18Z','currentColor')
        return f'<g transform="translate({n(W*.5)} 48) rotate({angle})">{arrow}</g>'
    caption = k['legend']
    icon = modifier_icon(code,aspect)
    if icon:
        return icon+print_text(caption,9,88,23,W-17,glyphs)
    if not caption:
        return ''
    if len(caption)==1 and code.startswith('Key'):
        return print_text(caption,11,36,41,W-16,glyphs)
    if '\n' in caption:
        return ''.join(print_text(s,11,31+i*46,32,W-15,glyphs) for i,s in enumerate(caption.splitlines()))
    return print_text(caption,10,58,26,W-15,glyphs)


# Resting strike-face dimensions in a single 72 × 70 switch cell. Wider caps
# keep their wall thickness; the broad spacebar is a shallow convex mould.
# Row order: function, numbers, Q, A, Z, bottom modifiers.
ROW_SCULPT = (
    (44.7, 49.4, 3.0), (45.2, 49.8, 3.1), (45.7, 50.0, 3.5),
    (46.0, 50.8, 4.0), (46.3, 51.2, 4.4), (45.5, 51.6, 4.7),
)


def strike_outline(x, y, w, h, radius):
    """A softly rounded mould with a slightly narrower rear and bowed front."""
    l, r, b = x, x+w, y+h
    q = radius
    return (f'M{n(l+q+1)} {n(y)} H{n(r-q-1)} '
            f'Q{n(r-.8)} {n(y)} {n(r-.7)} {n(y+q)} L{n(r)} {n(b-q)} '
            f'Q{n(r)} {n(b-.3)} {n(r-q)} {n(b)} Q{n((l+r)/2)} {n(b+.65)} {n(l+q)} {n(b)} '
            f'Q{n(l)} {n(b)} {n(l)} {n(b-q)} L{n(l+.65)} {n(y+q)} '
            f'Q{n(l+.8)} {n(y)} {n(l+q+1)} {n(y)}Z')


def outline_key(k, board_width, frame):
    w,h = k['w'],k['h']
    face_width,face_height,rest_y = ROW_SCULPT[k['row']]
    face_width += w-72
    if k['code'] == 'Space':
        face_width, face_height, rest_y = w-21, 50.5, 4.3
    elif k['code'] == 'Escape':
        # The embossed gold face and its rim extend past a normal 1u crown.
        face_width, face_height, rest_y = 52, 53.5, 2.6
    # Seen from above and a little right of centre, the left key field exposes
    # its right flanks. This lateral offset tapers across the full keyboard.
    skew = -7.5 + 13*(k['x']+w/2)/board_width
    x0 = (w-face_width)/2 + skew
    if k['code'] == 'Escape':
        x0 = max(6.5,x0)
    x1 = x0+face_width
    # Move the crown just enough to expose the rear slope at normal desktop scale.
    y0 = rest_y + 2.6 + 5.45*frame/(FRAMES-1)
    y1 = y0+face_height
    l, r, rear, toe = 2, w-2.1, 1.6, h-2.3
    sid = k['code']+'-'+str(frame)
    face_id = 'strike-'+sid
    clip_id = 'skirt-'+sid
    face = strike_outline(x0,y0,face_width,face_height,4.7)
    footprint = rect(l,rear,r-l,toe-rear,4.7,'inherit')
    defs = (f'<defs><path id="{face_id}" d="{face}"/>'
            f'<clipPath id="{clip_id}">'+rect(l,rear,r-l,toe-rear,4.7,'white')+'</clipPath></defs>')

    # Only the short cast shadow extends beyond the stationary foot. Keeping
    # it inside this switch cell leaves transparent pixels between neighbours.
    ivory = k['cap'] == 'ivory'
    occlusion = '.29' if ivory else '.21'
    shadow = rect(l+.35,rear+1.7,r-l+.95,toe-rear-.15,5.0,'#201823',f'opacity="{occlusion}"')
    shadow += rect(l+.60,rear+1.3,r-l+.30,toe-rear-.30,4.8,'#281d23','opacity=".36"')
    # Under rear-left illumination each wall has its own normal. Extend the
    # four fields slightly under the shoulder and beyond the foot so their
    # shared edge rolls smoothly without bleeding through the key gaps.
    a, z, rear_ext, toe_ext = l-5, r+5, rear-5, toe+5
    walls = {
        'rear': [(a,rear_ext),(z,rear_ext),(x1-3,y0+3),(x0+3,y0+3)],
        'left': [(a,rear_ext),(x0+3,y0+3),(x0+4,y1-3),(a,toe_ext)],
        'right': [(x1-3,y0+3),(z,rear_ext),(z,toe_ext),(x1-4,y1-3)],
        'front': [(a,toe_ext),(x0+4,y1-3),(x1-4,y1-3),(z,toe_ext)],
    }
    lighting = []
    for side,points in walls.items():
        light = 'wall-'+side
        if k['cap'] == 'gold':
            light = 'gilt-'+side
        if side in ('rear','front') and k['cap'] in ('ivory','blush','taupe','paleSlate'):
            light = 'pale-'+side
        lighting.append(path(rounded(points,1.3),'url(#'+light+')',f'id="{side}-{sid}"'))
    sleeve = '<g filter="url(#mould-round)">'+''.join(lighting)+'</g>'
    body = footprint+f'<g clip-path="url(#{clip_id})">{sleeve}</g>'

    metal = not ivory
    finish = 'red-lacquer' if k['cap']=='red' else ('pearl-face' if metal else 'matte-face')
    # The strike plane covers the skirt along one sharp, antialiased edge.
    top_layers = [use(face_id)]
    for layer in [finish,'metal-top' if metal else 'soft-top'] + (['paint'] if metal and k['cap'] != 'gold' else []):
        top_layers.append(f'<g fill="url(#{layer})">{use(face_id)}</g>')
    if metal:
        top_layers.append(path(f'M{n(x0+1.1)} {n(y0+face_height*.65)} L{n(x0+1.25)} {n(y0+5.2)} '
                               f'Q{n(x0+1.4)} {n(y0+.7)} {n(x0+5.4)} {n(y0+.7)} H{n(x1-6)}',
                               'none','stroke="#fff7e3" stroke-opacity=".32" stroke-width=".78" stroke-linecap="round"'))
    if k['code'] in ('KeyF','KeyJ'):
        top_layers.append(rect((x1+x0)/2-4.2,y1-4.4,8.4,1.25,.62,'#a0a79c','opacity=".52"'))
    scale = face_height/100
    ink = f'<g transform="translate({n(x0)} {n(y0)}) scale({scale:.5f})">'+use('label-'+k['code'])+'</g>'
    return defs+shadow+body+''.join(top_layers)+ink, face_width/face_height


def blend(a,b,t):
    values = [round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (1,3,5)]
    return '#'+''.join(f'{v:02x}' for v in values)


def appearance(k,frame,mode):
    base,pressed,ink = CAPS[k['cap']]
    t = 1-(1-frame/(FRAMES-1))**1.5
    if mode=='tone':
        return blend(base,pressed,t),ink,1
    if mode=='color':
        return blend(base,'#ffb850',t),blend(ink,'#622824',t),1
    return base,ink,.55+.45*t


def build(inputs, dest):
    design = json.loads((inputs/'layout_source.json').read_text(encoding='utf-8-sig'))
    glyphs = json.loads(((inputs/'glyphs.json') if (inputs/'glyphs.json').is_file() else CAP_SOURCE/'glyphs.json').read_text(encoding='utf8'))
    keys, W, H = design['keys'],design['width'],design['height']
    definitions = [materials(),make_case(design)]
    for ch,(_,d) in glyphs.items():
        if d:
            definitions.append(f'<path id="letter-{ord(ch)}" d="{d}"/>')
    for k in keys:
        for f in range(FRAMES):
            shape,aspect = outline_key(k,W,f)
            if f==0:
                definitions.append(f'<g id="label-{k["code"]}">'+legend(k,aspect,glyphs)+'</g>')
            definitions.append(f'<g id="shape-{k["code"]}-{f}">{shape}</g>')
    defs = '<defs>'+''.join(definitions)+'</defs>'
    def svg(height,body):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{W}" height="{height}" viewBox="0 0 {W} {height}" preserveAspectRatio="none">{defs}{body}</svg>')
    def key(k,f,mode):
        pigment,ink,alpha = appearance(k,f,mode)
        return f'<g fill="{pigment}" color="{ink}" opacity="{n(alpha)}">'+use(f'shape-{k["code"]}-{f}')+'</g>'
    def position(k):
        return f'translate({k["x"]} {k["y"]})'
    dest.mkdir(parents=True,exist_ok=True)
    for gap,gtag in [('clear',''),('dark','-dark')]:
        for mode,mtag in [('tone','-tone'),('color',''),('opacity','-opacity')]:
            stages = []
            for f in range(FRAMES):
                board = use('evo-'+gap)+''.join(f'<g transform="{position(k)}">'+key(k,f,mode)+'</g>' for k in keys)
                stages.append(f'<g transform="translate(0 {H*f})">{board}</g>')
            (dest/f'atlas{gtag}{mtag}.svg').write_text(svg(H*FRAMES,''.join(stages)),encoding='utf8')
    preview = ['<g data-gap="clear">'+use('evo-clear')+'</g><g data-gap="dark" display="none">'+use('evo-dark')+'</g>']
    for k in keys:
        stack=[]
        for f in range(FRAMES):
            parts=[]
            for mode in MODES:
                hide = '' if mode=='tone' else ' display="none"'
                parts.append(f'<g data-feedback="{mode}"{hide}>'+key(k,f,mode)+'</g>')
            hide = '' if f==0 else ' display="none"'
            stack.append(f'<g data-frame="{f}"{hide}>'+''.join(parts)+'</g>')
        preview.append(f'<g data-key="{k["code"]}" transform="{position(k)}">'+''.join(stack)+'</g>')
    (dest/'keyboard.svg').write_text(svg(H,''.join(preview)),encoding='utf8')
    layout = {'width':W,'height':H,'frames':FRAMES,'keys':[{s:k[s] for s in ('code','x','y','w','h')} for k in keys]}
    (dest/'layout.json').write_text(json.dumps(layout,separators=(',',':')),encoding='utf8')
    vector_package_info(ROOT.parents[1], 'owner-mix', inputs, dest, CAP_SOURCE)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs',type=Path,default=ROOT)
    parser.add_argument('--assets',type=Path,required=True)
    args = parser.parse_args()
    build(args.inputs,args.assets)
