"""Ancore Light's flat, unlit pad prints. Motif coordinates grow towards the typist."""
INK = '#201c24'
PAPER = '#fff2df'
RED = '#972e43'


def path(d, color=INK):
    return f'<path d="{d}" fill="{color}"/>'


def disk(x, y, radius, color=INK):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'


def line(d, color=INK, weight=2):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round"/>'


def star(x, y, size=6):
    return path(f'M{x},{y-size} q1,{size-1} {size},{size} q-{size-1},1 -{size},{size} q-1,-{size-1} -{size},-{size} q{size-1},-1 {size},-{size}Z', PAPER)


def visitor():
    return ''.join([
        path('M34 40 L49 7 L66 40Z'),
        path('M36 41 Q48 52 63 41 Q62 55 51 54 Q40 54 36 41Z', PAPER),
        path('M43 54 L57 54 L69 83 H30Z'),
        path('M40 83 H47 V92 H41Z M54 83 H60 V92 H54Z'),
        path('M38 93 H48 V96 H37Z M53 93 H63 V96 H53Z', PAPER)])


def selected(drawing, x, y, sx=1, sy=None):
    sy = sx if sy is None else sy
    return f'<g transform="translate({x} {y}) scale({sx} {sy})">{drawing}</g>'


def lamp_emblem():
    # White M and concentric globe with the three glints seen on the kit's spare Esc.
    return (path('M13 84 V23 H27 L50 63 L72 23 H87 V84 H71 V54 L53 82 H46 L29 54 V84Z', PAPER)
            + disk(50,52,14,PAPER) + disk(50,52,10,RED) + disk(50,52,6,PAPER)
            + disk(48,31,3,PAPER) + disk(54,24,2.4,PAPER) + disk(48,18,1.7,PAPER))


def lamp_sketch(name):
    if name == 'pendant-cutout':
        return (path('M49 0 H52 V26 L60 33 H41 L49 26Z') +
                path('M41 35 H59 L75 87 H25Z',PAPER) +
                path('M53 42 L47 60 H58Z M46 67 H58 L62 82 H41Z'))
    if name == 'pendant-block':
        return path('M49 0 H52 V18 H55 V40 H60 V63 H40 V40 H45 V18 H49Z')+path('M40 66 H60 L69 85 H31Z',PAPER)
    if name == 'pendant-dome':
        return (line('M50 0 V30',INK,2.5)+path('M29 49 A21 20 0 0 1 71 49Z')+
                path('M30 50 H70 L81 88 H19Z',PAPER)+path('M41 50 A9 9 0 0 0 59 50Z')+
                path('M48 83 H52 L54 91 H46Z')+disk(50,79,2.1))
    if name == 'angle-lamp':
        return (path('M26 53 L69 16 L73 18 L70 21 V86 L29 89 L27 83 L62 79 V39 L48 55Z')+
                path('M29 55 H49 L60 80 L27 85Z',PAPER)+line('M65 33 L65 78',RED,1.6))
    if name == 'double-horn':
        return (path('M7 26 L32 39 V61 L7 75Z M93 27 L68 39 V61 L93 72Z',PAPER)+
                path('M31 31 L50 43 L76 30 V69 L50 54 L31 65Z',RED)+
                line('M49 50 V81 H92',INK,3.8)+disk(49,81,3.1))
    if name == 'island':
        return (selected(visitor(),40,8,.69)+line('M25 0 V12',INK,2)+disk(25,16,2.3,'#78ba9c')+
                path('M7 58 L25 48 L77 55 L67 63 L35 65Z',PAPER))
    if name == 'projector' or name == 'projector-red':
        c = RED if name.endswith('red') else INK
        return (path('M35 83 Q38 70 47 65 L48 58 Q32 55 39 40 Q41 27 54 25 Q78 23 79 47 Q80 59 69 64 L66 68 Q77 72 84 84Z',c)+
                path('M16 35 L48 44 V53 L16 66Z',PAPER)+disk(49,49,10.2,PAPER))
    if name == 'globe-and-reader':
        return (disk(36,31,17,PAPER)+path('M18 45 H54 L48 50 H40 V80 H63 V84 H20 V81 H32 V50 L25 48Z')+
                selected(visitor(),47,44,.37)+line('M17 84 H83',INK,3))
    if name == 'spotlight':
        return path('M8 57 L90 28 V81Z',PAPER)+selected(visitor(),48,16,.48)
    if name == 'stairs':
        return (star(22,18,3.5)+line('M15 84 V73 H26 V63 H38 V54 H49 V44 H60 V36 H78 V29',INK,3.5)+
                selected(visitor(),48,16,.23)+path('M54 76 H79 V81 H54Z',PAPER)+path('M54 81 H79 V87 H54Z'))
    if name == 'swing-arm':
        return (path('M29 16 H38 L42 40 H26Z')+path('M26 41 H42 L54 83 H18Z',PAPER)+
                line('M39 22 Q46 20 54 32 L74 65 L91 83',INK,2)+disk(72,62,2.8))
    if name == 'arch-star':
        return line('M31 79 V62 Q31 48 49 47 Q67 48 67 62 V79',INK,3.7)+star(49,42,17)
    if name == 'door':
        return (selected(visitor(),0,34,.53)+path('M45 21 H62 V81 H45Z',PAPER)+
                path('M61 18 L81 25 V80 L61 85Z')+disk(68,56,1.9,PAPER)+line('M11 82 H45',INK,2))
    if name == 'table-shade':
        return (path('M17 56 Q17 28 49 27 Q82 27 84 56Z')+
                path('M20 58 H81 L88 76 H12Z',PAPER)+path('M24 77 H76 V81 H24Z')+line('M16 83 H84',INK,2))
    if name == 'elbow':
        return (path('M29 23 Q29 15 38 16 L53 17 Q63 18 63 26 V48 H75 Q79 48 79 53 V80 H65 V63 H49 V34 H43Z')+
                path('M31 35 H40 L45 80 H25Z',PAPER)+disk(36,24,9)+disk(36,24,5.4,PAPER))
    if name == 'profile':
        return (path('M19 83 L42 49 L29 41 L38 29 Q53 18 69 28 Q81 32 87 50 Q90 59 84 67 L72 53 Q61 70 66 77 L80 83Z')+
                path('M15 83 L39 48 L28 41 L49 46 L42 56 L49 62 Q50 70 38 82Z',PAPER))
    if name == 'monogram':
        return lamp_emblem()
    raise ValueError(name)


# The square-cut title on both novelty Returns has clipped corners, open
# counters and short middle bars; use drawn letters to preserve that detail.
TITLE = {
    'A':['01110','11011','11011','11111','11011','11011','11011'],
    'N':['11011','11111','11111','11111','11011','11011','11011'],
    'C':['01111','11000','11000','11000','11000','11000','01111'],
    'O':['01110','11011','11011','11011','11011','11011','01110'],
    'R':['11110','11011','11011','11110','11100','11010','11011'],
    'E':['11111','11000','11000','11110','11000','11000','11111'],
    'L':['11000','11000','11000','11000','11000','11000','11111'],
    'I':['111','011','011','011','011','011','111'],
    'G':['01111','11000','11000','11011','11011','11011','01111'],
    'H':['11011','11011','11011','11111','11011','11011','11011'],
    'T':['11111','00110','00110','00110','00110','00110','00110']}


def title(word):
    x = 0
    parts = []
    for char in word:
        for y, cells in enumerate(TITLE[char]):
            for i,v in enumerate(cells):
                if v=='1': parts.append(f'M{x+i} {y}h1.03v1.03h-1.03Z')
        x+=len(TITLE[char][0])+1
    return path(' '.join(parts),PAPER)


def return_print(width, height, iso):
    if not iso:
        return (star(width*.075,height*.13,5.3)+selected(visitor(),width*.30,height*.06,1.08)+
                selected(title('ANCORE'),width*.585,height*.32,2.66)+
                selected(title('LIGHT'),width*.585,height*.55,2.66))
    result=(selected(title('ANCORE'),width*.14,height*.105,2.25)+
            selected(title('LIGHT'),width*.14,height*.19,2.25)+
            line(f'M{width*.83} 0 V{height*.24}',INK,2.3)+
            path(f'M{width*.83} {height*.22} l8 10 h-16Z')+
            selected(visitor(),width*.36,height*.48,1.23))
    for x,y,r in [(59,32,1.7),(66,28,1.0),(75,35,1.25),(85,32,1.1),(38,42,1.4),
                  (51,38,1.3),(70,41,1.2),(91,40,1.4),(44,49,1.1),(59,47,1.4),
                  (81,46,1.1),(33,56,1.2),(49,55,1.2),(72,52,1.1),(87,51,1.2),
                  (42,62,1.2),(65,60,1.2)]:
        result+=disk(width*x/100,height*y/100,r,PAPER)
    return result
