"""Generate the Kick75 low-profile model's six vector atlases and interactive SVG."""
import argparse
import sys
import json
from pathlib import Path

from artwork import case_art, materials, media_symbol, n, path, rect, squircle, text_outline, use


ROOT = Path(__file__).resolve().parent
CAP_SOURCE = ROOT.parents[3] / 'keycaps/Kick75-nSA/2d'
sys.path.insert(0, str(ROOT.parents[4]/'tools'))
from keyboard_assets import vector_package_info
FRAMES = 7
MODES = ('tone', 'color', 'opacity')
PIGMENTS = {
    # Idle resin, compressed resin, pad-print ink. The right rail and bottom
    # row in the photograph sit in noticeably different ambient light.
    'chalk': ('#d7d5c7', '#aaab9e', '#727669'),
    'stone': ('#929084', '#62655c', '#f0efe2'),
    'green': ('#319457', '#246b43', '#f2f2df'),
    'blue': ('#1d5092', '#183863', '#eff1ed'),
    'yellow': ('#d3a34e', '#a17b42', '#676354'),
}


def blend(a, b, t):
    rgb = (round(int(a[i:i+2], 16)*(1-t) + int(b[i:i+2], 16)*t) for i in (1, 3, 5))
    return '#' + ''.join(f'{v:02x}' for v in rgb)


def appearance(key, frame, mode):
    base, pressed, ink = PIGMENTS[key['cap']]
    if key['cap'] == 'stone':
        base = blend(base, '#5f6359', [0, .02, .13, .22, .27, .32][key['row']])
    t = 1-(1-frame/(FRAMES-1))**1.35
    if mode == 'tone':
        return blend(base, pressed, t), ink, 1
    if mode == 'color':
        return blend(base, '#faba61', t), blend(ink, '#67422a', t), 1
    return base, ink, .55+.45*t


def face_dimensions(key):
    w, h = key['w'], key['h']
    # Measured in desk-plane-corrected 72 px switch units. Extra width on
    # the long moulds remains on their strike plane, not in deeper sidewalls.
    if key['code'] == 'Space':
        return w-16, h-14, 18
    df = 13.6 if key['row'] == 0 else 14
    return w-df, h-df, 15.5 if w <= 100 else 16.2


def legend(key, glyphs):
    code, label = key['code'], key['legend']
    w, h, _ = face_dimensions(key)
    if code in ('KeyF', 'KeyJ', 'ArrowUp'):
        dark = '#454840' if code == 'ArrowUp' else '#969b8b'
        bar = rect(w/2-7.5, h-14, 15, 2.4, 1.2, dark, 'opacity=".65"')
        bar += rect(w/2-6.9, h-13.6, 13.8, 1.05, .5, '#f0efdb', 'opacity=".64"')
    else:
        bar = ''
    if code.startswith('Arrow'):
        angle = {'ArrowUp': 0, 'ArrowRight': 90, 'ArrowDown': 180, 'ArrowLeft': 270}[code]
        d = 'M-4.5 2L0 -1.9L4.5 2'
        return bar + path(d, 'none', f'transform="translate({n(w/2)} {n(h/2)}) rotate({angle})" '
                          'stroke="currentColor" stroke-width="2.05" stroke-linecap="round" stroke-linejoin="round"')
    if code.startswith('F') and code[1:].isdigit():
        symbol = media_symbol(int(code[1:]))
        return (f'<g transform="translate({n(w*.19)} {n(h*.17)}) scale(.64)">{symbol}</g>'
                + text_outline(glyphs, label, w*.20, h*.79, 12.2, w*.74, 3.5, weight=.32))
    if '\n' in label:
        top, bottom = label.split('\n', 1)
        x = min(17, w*.205)
        return (text_outline(glyphs, top, x, h*.39, 15.1, w*.7, weight=.26) +
                text_outline(glyphs, bottom, x, h*.80, 15.6, w*.7, weight=.26))
    if code.startswith('Key'):
        return bar + text_outline(glyphs, label, w/2, h/2+6.4, 18.1, w*.7, center=True, weight=.48)
    return text_outline(glyphs, label, w/2, h/2+4.3, 12.5, w*.85, 6, center=True, weight=.44)


def key_shape(key, board_width, frame):
    w, h = key['w'], key['h']
    fw, fh, radius = face_dimensions(key)
    t = frame/(FRAMES-1)
    # Perspective shifts a crown outward across the board. Travel makes it
    # approach its switch centre while reducing the visible front skirt.
    projection = ((key['x']+w/2)/board_width-.5)*7.5
    x = (w-fw)/2 + projection*(1-t*.45)
    y = (h-fh)/2-1.2+2.7*t
    x1, y1 = x+fw, y+fh
    l, rear, r, toe = 1.45, 1.05, w-1.45, h-1.85
    foot = squircle(l, rear, r-l, toe-rear, 4.9)
    d = squircle(x, y, fw, fh, radius)
    code_frame = f'{key["code"]}-{frame}'
    foot_id, face_id = 'skirt-'+code_frame, 'face-'+code_frame
    definitions = (f'<defs><path id="{face_id}" d="{d}"/>'
                   f'<clipPath id="{foot_id}">{path(foot, "white")}</clipPath></defs>')
    # Extend the flat wall fields under the crown. Rounded corners expose
    # their slope changes without a dark outline around the whole key.
    a, b, c, e = l-2, rear-2, r+2, toe+2
    pad, off = 1, 5
    xl, xr, yt, yb = x+radius, x1-radius, y+radius, y1-radius
    walls = {
        'back': [(l+off,b),(r-off,b),(xr,y+pad),(xl,y+pad)],
        'left': [(a,rear+off),(x+pad,yt),(x+pad,yb),(a,toe-off)],
        'front': [(l+off,e),(xl,y1-pad),(xr,y1-pad),(r-off,e)],
        'right': [(c,rear+off),(c,toe-off),(x1-pad,yb),(x1-pad,yt)],
        'nw': [(a,rear+off),(a,b),(l+off,b),(xl,y+pad),(xl,yt),(x+pad,yt)],
        'ne': [(r-off,b),(c,b),(c,rear+off),(x1-pad,yt),(xr,yt),(xr,y+pad)],
        'se': [(c,toe-off),(c,e),(r-off,e),(xr,y1-pad),(xr,yb),(x1-pad,yb)],
        'sw': [(l+off,e),(a,e),(a,toe-off),(x+pad,yb),(xl,yb),(xl,y1-pad)],
    }
    lighting = []
    for side, points in walls.items():
        polygon = 'M'+'L'.join(f'{n(i)} {n(j)}' for i,j in points)+'Z'
        lighting.append(path(polygon, 'url(#wall-'+side+')'))
    layers = [definitions,
              rect(l+.1, rear+2, r-l+.4, toe-rear-.35, 4.8, '#1e211d', 'opacity=".46"'),
              path(foot, 'inherit'),
              f'<g clip-path="url(#{foot_id})"><g filter="url(#frost)">{"".join(lighting)}</g></g>',
              use(face_id)]
    for finish in ('dish', 'dish-depth', 'grain'):
        opacity = ' opacity=".36"' if finish == 'grain' else ''
        layers.append(f'<g fill="url(#{finish})"{opacity}>{use(face_id)}</g>')
    # Shallow moulded rim catches a little light, chiefly on the rear and
    # left. Keep the broad face matte and nearly flat.
    layers.append(f'<g fill="none" stroke="url(#crown-rim)" stroke-width=".70">{use(face_id)}</g>')
    layers.append(f'<g transform="translate({n(x)} {n(y)})">{use("label-"+key["code"])}</g>')
    return ''.join(layers)


def build(inputs, dest):
    design = json.loads((inputs/'layout_source.json').read_text(encoding='utf-8-sig'))
    # Latin legend outlines derive from Bitstream Vera Sans Roman. Their
    # notice ships in licenses/Bitstream-Vera.txt with the generated model.
    glyphs = json.loads(((inputs/'glyphs.json') if (inputs/'glyphs.json').is_file() else CAP_SOURCE/'glyphs.json').read_text(encoding='utf8'))
    keys, width, height = design['keys'], design['width'], design['height']
    definitions = [materials(), case_art(design, glyphs)]
    for ch, (_, d) in glyphs.items():
        if d:
            definitions.append(f'<path id="letter-{ord(ch)}" d="{d}"/>')
    for key in keys:
        code = key['code']
        definitions.append(f'<g id="label-{code}">{legend(key, glyphs)}</g>')
        for frame in range(FRAMES):
            definitions.append(f'<g id="shape-{code}-{frame}">{key_shape(key, width, frame)}</g>')
    defs = '<defs>'+''.join(definitions)+'</defs>'

    def svg(h, content):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{width}" height="{h}" viewBox="0 0 {width} {h}" preserveAspectRatio="none">{defs}{content}</svg>')

    def piece(key, frame, effect):
        pigment, ink, alpha = appearance(key, frame, effect)
        return (f'<g fill="{pigment}" color="{ink}" opacity="{n(alpha)}">'
                +use(f'shape-{key["code"]}-{frame}')+'</g>')

    def position(key):
        return f'translate({key["x"]} {key["y"]})'

    dest.mkdir(parents=True, exist_ok=True)
    for gap, gap_tag in [('clear',''), ('dark','-dark')]:
        for effect, effect_tag in [('tone','-tone'), ('color',''), ('opacity','-opacity')]:
            stages = []
            for frame in range(FRAMES):
                board = use('kick-'+gap)
                board += ''.join(f'<g transform="{position(key)}">{piece(key,frame,effect)}</g>' for key in keys)
                stages.append(f'<g transform="translate(0 {height*frame})">{board}</g>')
            (dest/f'atlas{gap_tag}{effect_tag}.svg').write_text(svg(height*FRAMES, ''.join(stages)),encoding='utf8')

    preview = ['<g data-gap="clear">'+use('kick-clear')+'</g><g data-gap="dark" display="none">'+use('kick-dark')+'</g>']
    for key in keys:
        stack = []
        for frame in range(FRAMES):
            effects = []
            for mode in MODES:
                hidden = '' if mode == 'tone' else ' display="none"'
                effects.append(f'<g data-feedback="{mode}"{hidden}>{piece(key,frame,mode)}</g>')
            hidden = '' if frame == 0 else ' display="none"'
            stack.append(f'<g data-frame="{frame}"{hidden}>{"".join(effects)}</g>')
        preview.append(f'<g data-key="{key["code"]}" transform="{position(key)}">{"".join(stack)}</g>')
    (dest/'keyboard.svg').write_text(svg(height, ''.join(preview)), encoding='utf8')
    layout = {'width':width, 'height':height, 'frames':FRAMES,
              'keys':[{k:key[k] for k in ('code','x','y','w','h')} for key in keys]}
    (dest/'layout.json').write_text(json.dumps(layout, separators=(',',':')), encoding='utf8')
    vector_package_info(ROOT.parents[1], 'nsa-stock', inputs, dest, CAP_SOURCE)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, default=ROOT)
    parser.add_argument('--assets', type=Path, required=True)
    args = parser.parse_args()
    build(args.inputs, args.assets)
