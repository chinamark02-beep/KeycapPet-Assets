"""Optical layout of FBB GEOMET 200. All mark positions are local crown or front coordinates."""
from math import cos, sin, pi
from press import glyph, g, p, l, circle, box

BLUE = '#005182'
RED = '#a72a37'
IVORY = '#f7f5e9'
BLACK = '#140f0d'


def label(s, width, height=17, x=50, y=56, c=BLUE, *, bold=False, weight=1.7,
          face='Arial', left=False):
    """Set the exact ink bounds, ignoring font sidebearings and ascender padding."""
    d, a, b = glyph(s, face, bold)
    ox = x if left else x - width / 2
    path = (f'<path d="{d}" fill="{c}" fill-rule="evenodd" stroke="{c}" '
            f'stroke-width="{weight}" stroke-linejoin="round"/>')
    return g(path, f'translate({ox:.3f} {y-height/2:.3f}) scale({width/a:.6f} {height/b:.6f})')


def front(s):
    # All fronts read left to right from the typist. The wide keypad zero is left-aligned.
    def mark(ch, width, h=20, x=50, y=15):
        return label(ch, width, h, x, y, BLACK, bold=True, weight=.4)
    if len(s) == 2 and s[0] == 'K':
        return mark(s, 29, 17)
    if s == '.':
        return circle(50, 14, 3, BLACK)
    # The sheet uses the unshifted punctuation first, followed by its shifted partner.
    if len(s) == 2:
        sizes = {'[':(8,22,15), ']':(8,22,15), '{':(9,22,15), '}':(9,22,15),
                 ';':(5,17,16), ':':(4,14,15), "'":(4.5,8,13), '"':(10,8,13),
                 ',':(5,8,17), '.':(4.5,4.5,16), '<':(14,13,15), '>':(14,13,15),
                 '/':(12,20,15), '?':(15,20,15), '|':(3.2,23,15), '\\':(12,20,15)}
        return ''.join(mark(ch, *sizes[ch][:2], x, sizes[ch][2]) for ch,x in zip(s,(28,72)))
    d, a, b = glyph(s, 'Arial', True)
    h = 22 if s == 'Q' else 20
    return mark(s, min(30, a*h/b*1.1), h)


def numpair(top, lower):
    positions = {'~':(25,8,23), '!':(4,24,23), '@':(23,26,25), '#':(18,24,23),
                 '$':(16,28,24), '%':(25,24,23), '^':(16,14,20), '&':(19,24,23),
                 '*':(14,13,17), '(':(8,28,25), ')':(8,28,25), '_':(16,3,39),
                 '+':(15,15,26), '|':(3.2,28,23)}
    w,h,y = positions[top]
    upper = label(top,w,h,11,y,left=True)
    w,h = {'\x60':(7,6), '-':(10,3), '=':(16,9), '1':(10,24), '\\':(12,23)}.get(lower,(16,24))
    return upper + label(lower,w,h,11,89,left=True)


def command(rows):
    # Multi-mode buttons have horizontal rules. Two-line phrases have none.
    positions = {1:([56],[]), 2:([20,92],[56]), 3:([20,56,92],[38,74])}
    centers, rules = positions[len(rows)]
    return (''.join(label(s,w,15,y=y) for (s,w),y in zip(rows,centers)) +
            ''.join(box(6,y-1.85,88,3.7,BLUE) for y in rules))


def phrase(a, b, wa, wb, height=15, x=50, cy=56, gap=22):
    return label(a,wa,height,x,cy-gap/2) + label(b,wb,height,x,cy+gap/2)


commands = {
    'E': [('IN/MM',63), ('CAR/POL',89)],
    'R': [('FORMAT',84), ('TOL',39), ('ON/OFF',78)],
    'Y': [('TEXT',49)],
    'I': [('INSERT',72), ('DELETE',76)],
    'O': [('GO TO',66)],
    'BracketLeft': [('LIST',41)],
    'BracketRight': [('RECORD',85), ('END',41)],
    'H': [('COMPS',73), ('RECALL',78), ('FEATURE',89)],
    'J': [('ORIENT',74)],
    'K': [('OFFSET',75), ('ALIGN',59)],
    'L': [('FCS',39), ('ORIGIN',69)],
    'Semicolon': [('ROT',41), ('TRANS',67)],
    'Slash': [('PLANE',65), ('FIT',29), ('CIRCLE',70)]
}


def ellipse(rx, ry, x=50, y=57, weight=4):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" '
            f'stroke="{BLUE}" stroke-width="{weight}"/>')


def metrology(ch):
    """The five lower-row constructions carry a small n in the upper left."""
    n = label('n',11,12,13,14)
    if ch == 'Z':
        return n + label('SP',23,12,82,14) + ellipse(29,29,y=62)
    if ch == 'X':
        return n + ellipse(28,11.5,y=62) + l('M12 62H88M50 40V84',BLUE,3.6)
    if ch == 'C':
        body = ellipse(15,6.5,0,-25)
        body += l('M-15 -25V25A15 6.5 0 0 0 15 25V-25M0 -46V-25M0 32V46',BLUE,4)
        return n + g(body,'translate(50 62) rotate(31)')
    if ch == 'V':
        return n + circle(50,62,29,BLUE)
    if ch == 'B':
        return n + l('M20 86L38 39H82L77 86Z',BLUE,4)
    if ch == 'N':
        return box(22,39,20,45,BLUE) + box(58,39,20,45,BLUE)
    if ch == 'M':
        points = [(50+r*sin(i*pi/5),58-r*cos(i*pi/5)) for i in range(10) for r in [32 if i%2==0 else 15]]
        return p('M'+'L'.join(f'{x:.3f} {y:.3f}' for x,y in points)+'Z',BLUE)
    raise ValueError(ch)


def mountains(mode):
    # Profiles are optically fitted to each face. The thin white stroke crosses at two heights.
    d,w = {
        'badge': ('M7 84L41 18L75 84ZM28 44L49 84M42 84L68 34L92 84Z',4.1),
        'ansi': ('M14 93L61 20L108 93ZM49 39L85 93M62 93L98 37L134 93Z',4.2),
        'iso': ('M64 251L104 171L144 251ZM94 191L124 251M104 251L135 190L165 251Z',4.4)
    }[mode]
    return (f'<path d="{d}" stroke="{IVORY}" fill="none" stroke-linejoin="miter" '
            f'stroke-width="{w}" stroke-linecap="butt"/>')


def geomet(iso=False):
    if iso:
        title = label('GEOMET',119,20,108,22,IVORY,bold=True,weight=1)
        number = label('200',76,35,129,57,IVORY,bold=True,weight=.6)
        return mountains('iso') + title + number
    title = label('GEOMET',121,20,213,34,IVORY,bold=True,weight=1)
    number = label('200',77,35,235,72,IVORY,bold=True,weight=.6)
    return mountains('ansi') + title + number


def emblem():
    # The red mark has a ring, angled pin and two separate curved lobes.
    path = ('M51 55A19 19 0 1 1 13 55A19 19 0 1 1 51 55Z '
            'M35 36L46 20L55 26L44 40 M45 20A5.7 5.7 0 1 1 55 26 '
            'M56 29C76 34 84 52 78 72L58 60Q59 44 50 38Z '
            'M55 66L72 77C67 95 43 102 34 80Q49 78 55 66Z')
    return l(path, RED, 3.4)


def mark(name):
    if name == 'Arc':
        return p('M20 56A30 30 0 1 1 50 86V71A15 15 0 1 0 35 56Z',BLUE)
    if name == 'Petals':
        return ''.join(g(p('M0 -11C-4 -11 -7 -20 -7 -24a7 7 0 0 1 14 0C7 -20 4 -11 0 -11Z',BLUE),
                         f'translate(50 56) rotate({angle})') for angle in range(0,360,45))
    if name == 'Emblem':
        return emblem()
    if name == 'Mountains':
        return mountains('badge')
    if name == 'FBB':
        word = label('FBB',80,36,50,56,face='Arial Black',weight=.7)
        return g(word,'translate(9.5 0) skewX(-9.6)')
    if name == 'Squares':
        return box(20,56,30,30,BLUE)+box(50,26,30,30,BLUE)
    if name == 'Bars':
        return ''.join(box(18,y,64,15,BLUE,7.5) for y in (25,49,73))
    if name == 'Hourglass':
        return p('M20 26H80L50 56Z M20 86H80L50 56Z',BLUE)
    if name == 'Arcs':
        return (f'<path d="M21 26A29 29 0 0 0 79 26M21 86A29 29 0 0 1 79 86" '
                f'fill="none" stroke="{BLUE}" stroke-width="10"/>')
    if name == 'Cross':
        return p('M19 42L34 26L50 42L66 26L81 42L65 58L81 74L66 90L50 74L34 90L19 74L35 58Z',BLUE)
    if name == 'DotGrid':
        return ''.join(circle(28+x*22,35+y*22,8,BLUE) if (x+y)%2 == 0 else
                       ellipse(6.2,6.2,28+x*22,35+y*22,3.6) for x in range(3) for y in range(3))
    raise ValueError(name)


def stripes(width,height):
    return ''.join(box(round(width/2 - 46 + j*15.5 + row*7.75,3),8 + row*49,7.75,49,BLUE)
                   for row in range(2) for j in range(6))


def alpha(ch):
    if ch in commands:
        return command(commands[ch])
    if ch == 'Q':
        return label('n',13,14,13,44) + label('RQ',28,16,79,44) + label('QUALIFY',88,16,y=66)
    if ch == 'W':
        return phrase('CHOOSE','STYLUS',87,77)
    if ch == 'T':
        return ellipse(30,30)
    if ch == 'U':
        return phrase('STEP &','REPEAT',67,76)
    if ch == 'P':
        return label('SCROLL',79,15) + p('M50 9L60 30H40Z M40 82H60L50 103Z',BLUE)
    if ch == 'A':
        return l('M21 56H79M50 26V86',BLUE,4) + circle(50,26,5,BLUE) + circle(50,86,5,BLUE)
    if ch == 'S':
        return l('M20 56H80',BLUE,4) + circle(20,56,5,BLUE) + circle(80,56,5,BLUE)
    if ch == 'D':
        return l('M32 56H68M35 83L65 30',BLUE,3.7)
    if ch == 'F':
        return l('M88 79H12L65 24M67 79Q65 63 54 52',BLUE,3.8) + p('M44 45L60 50L50 60Z',BLUE)
    if ch == 'G':
        return l('M28 94L72 19',BLUE,4)
    if ch == 'Quote':
        return (label('ICS',26,15,17,20) + label('PCS',30,15,81,20) +
                l('M34 20H62M40 15L34 20L40 25M56 15L62 20L56 25',BLUE,2.6) +
                box(6,54.2,88,3.6,BLUE) + phrase('RECALL','PCS',78,40,cy=81,gap=21))
    if ch in ('Comma','Period'):
        # Same construction with the short, inward-facing ticks mirrored.
        cross = l('M20 76L81 15M20 43L81 104M70 26L76 32M49 47L55 53M48 71L42 77M69 92L63 98',BLUE,4)
        return cross if ch == 'Comma' else g(cross,'translate(100 0) scale(-1 1)')
    return metrology(ch)


def needle(x,y,angle):
    return g(p('M0 -30L7 24L0 30L-7 24Z',BLUE),f'translate({x} {y}) rotate({angle})')


def compass(direction):
    angle,axis = {'Up':(0,'N'), 'Right':(90,'E'), 'Down':(180,'S'), 'Left':(-90,'W')}[direction]
    return needle(50,55,angle) + label(axis,14 if axis=='W' else 11,13,82,96)


def pad_digit(ch):
    if ch == '7' or ch == '3':
        return None
    if ch == '9':
        return needle(69,41,45) + label('+Y',21,13,18,94)
    if ch == '1':
        return needle(32,72,-135) + label('−Y',21,13,82,16)
    if ch == '4':
        return needle(38,56,-90) + label('−X',20,13,84,56)
    if ch == '6':
        return needle(62,56,90) + label('+X',20,13,16,56)
    if ch == '5':
        return circle(50,55,19,BLUE)
    if ch in '82':
        return needle(50,55,0 if ch == '8' else 180)
    if ch == '0':
        return label('INSERT',89,18,61,56)
    if ch == '.':
        return label('DEL',47)
    raise ValueError(ch)
