"""Original vector reconstructions of the novelty legends in the owner's photo.

Each key face is 100 units high. The x axis uses the same scale so circular
details stay circular on wide keys. Paths move with the key face.
"""
import json
from math import ceil, cos, hypot, radians, sin, tau
from pathlib import Path

ESC_SPIRAL = json.loads(Path(__file__).with_name('esc-spiral.json').read_text(encoding='utf8'))


INK = '#242021'
CREAM = '#fff0d9'
RED = '#c63738'


def path(d, fill=INK, extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, color, width=3):
    return path(d, 'none', f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"')


def circle(x, y, r, color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def centered(svg, aspect, scale=1):
    return f'<g transform="translate({50 * (aspect - scale):.2f} {50 * (1 - scale):.2f}) scale({scale})">{svg}</g>'


def esc_plate(aspect):
    width = 100 * aspect
    # Top-face coordinates run from the back-left corner towards the user.
    field_width, field_height = width - 8, 94
    x, y = 4 + field_width * ESC_SPIRAL['centerX'], 3 + field_height * ESC_SPIRAL['centerY']
    pitch = field_height * ESC_SPIRAL['pitch']
    initial = radians(ESC_SPIRAL['startAngleDegrees'])
    farthest = hypot(max(x, width-x), max(y, 100-y))
    steps = ceil(farthest / pitch * 64) + 1
    points = []
    for i in range(steps+1):
        radius = pitch * i / 64
        angle = initial + tau * i / 64
        points.append(f'{x+radius*cos(angle):.2f},{y+radius*sin(angle):.2f}')
    ridge = 'M' + ' L'.join(points)
    parts = ['<linearGradient id="evo-gold" x1="0" y1="0" x2=".92" y2=".68">'
             '<stop stop-color="#ba9354"/><stop offset=".28" stop-color="#f4dfa0"/>'
             '<stop offset=".62" stop-color="#dfbd73"/><stop offset="1" stop-color="#b38b4c"/></linearGradient>',
             f'<rect x="3" y="2" width="{width-6:.2f}" height="96" rx="6" fill="url(#evo-gold)"/>',
             f'<clipPath id="evo-esc-emboss"><rect x="4" y="3" width="{width-8:.2f}" height="94" rx="5"/></clipPath>',
             '<g clip-path="url(#evo-esc-emboss)">']
    width_of_ridge = field_height * ESC_SPIRAL['width']
    # The shared studio key is above the back-left corner. The rounded
    # thread catches light there and throws a narrow shadow lower-right.
    parts.append(f'<g transform="translate(.65 .85)" opacity=".70">{line(ridge, "#9f7742", width_of_ridge)}</g>')
    parts.append(line(ridge, '#d5b06c', width_of_ridge*.90))
    parts.append(f'<g transform="translate(-.45 -.60)" opacity=".88">{line(ridge, "#fff0bd", width_of_ridge*.56)}</g>')
    parts.append('</g>')
    return ''.join(parts)


def tower():
    return (path('M46 9H51V28L59 39H38L46 28Z') +
            path('M35 41H63L74 84H21Z', CREAM) +
            path('M56 55L60 74H49Z M39 63H44L39 79H35Z'))


# Each cell is a stroke in the squared lettering printed on the Enter key.
BLOCK_LETTERS = {
    'A': ('111','101','111','101','101'), 'N': ('1001','1101','1011','1001','1001'),
    'C': ('111','100','100','100','111'), 'O': ('111','101','101','101','111'),
    'R': ('111','101','111','110','101'), 'E': ('111','100','110','100','111'),
    'L': ('100','100','100','100','111'), 'I': ('1','1','1','1','1'),
    'G': ('111','100','101','101','111'), 'H': ('101','101','111','101','101'),
    'T': ('111','010','010','010','010')
}


def wordmark(text, x, y, size):
    strokes = []
    column = 0
    for char in text:
        rows = BLOCK_LETTERS[char]
        for row, bits in enumerate(rows):
            for col, bit in enumerate(bits):
                if bit == '1':
                    strokes.append(f'M{column+col} {row}h1v1h-1Z')
        column += len(rows[0]) + 1
    return f'<g transform="translate({x:.2f} {y}) scale({size:.2f})">' + path(''.join(strokes), CREAM) + '</g>'


def motif(code, aspect):
    if code == 'Escape':
        return esc_plate(aspect)
    if code == 'Enter':
        width = 100 * aspect
        block = min((width * .42) / 24, 4.1)
        figure = path('M43 12L53 33H33Z') + path('M36 35H50L48 47H38Z', CREAM)
        figure += path('M39 49H47L59 80H27Z') + line('M37 81V89M48 81V89', CREAM, 2)
        glint = path('M18 15L20 21L26 23L20 25L18 31L16 25L10 23L16 21Z', CREAM)
        return (glint + f'<g transform="translate({width*.40-43:.2f} 0)">{figure}</g>'
                + wordmark('ANCORE', width*.55, 30, block) + wordmark('LIGHT', width*.55, 55, block))
    if code == 'Backspace':
        width = 100 * aspect
        bow = (path('M0 16L98 50L0 81Z M194 16L97 50L194 81Z', CREAM)
               + path('M55 25L137 68V26L55 68Z', RED)
               + line('M97 51V88H192', INK, 4) + circle(97,88,4,INK))
        return f'<g transform="translate({width*.12:.2f} 10) scale({width*.76/194:.4f} .83)">{bow}</g>'
    if code == 'F13':
        return centered(tower(), aspect)
    art = {
        'PrintScreen': line('M48 9V38', INK, 3) + path('M42 35H54V60H59V78H37V60H42Z')
            + path('M37 79H59L66 88H30Z', CREAM),
        'ScrollLock': line('M50 8V27', INK, 3) + path('M26 47Q27 22 49 22Q69 22 73 47Z')
            + path('M25 48H74L83 87H17Z', CREAM) + circle(49,53,6,INK)
            + path('M47 61L53 70H42Z M47 73L52 81H42Z'),
        'Pause': path('M18 54L72 14L63 51Z') + line('M71 14V86H23', INK, 4)
            + line('M62 33V79', RED, 2),
        'ControlLeft': path('M25 23Q25 16 33 16H57V43H72V65H87V83H64V62H48V41H25Z')
            + circle(34,27,8,CREAM) + path('M32 39H39L47 84H22Z', CREAM),
        'AltRight': path('M15 54Q21 20 49 20Q79 21 84 54Z')
            + path('M16 57H82L88 75H11Z', CREAM) + line('M12 78H89M20 80V84M77 80V84', INK, 3),
        'MetaRight': line('M31 82V57Q31 46 42 43M70 82V57Q70 46 59 43', INK, 5)
            + path('M50 18Q50 35 64 40Q52 43 50 59Q47 44 36 40Q48 36 50 18Z', CREAM),
        'ControlRight': path('M28 34Q47 9 73 29Q88 40 82 63L67 57L62 74L79 83H40L49 63L33 54Z')
            + path('M17 84L46 36L59 45L45 58L51 66L40 84Z', CREAM),
        'Home': path('M15 15H61V65H15Z M62 39H83V84H37V64H62Z', CREAM)
            + path('M62 18H66V40H62Z') + line('M35 66V83H82V41', CREAM, 3)
            + path('M30 28L54 34L44 39L51 49L46 53L38 42L34 50Z', RED),
        'PageUp': path('M15 19H49V34H68V20H85V81H14Z', CREAM)
            + line('M49 28C24 29 24 66 47 68C70 70 78 41 61 34', RED, 5)
            + circle(50,48,12,RED) + line('M50 49L62 25', INK, 4),
        'End': circle(58,45,20,INK) + path('M56 60Q39 63 33 81H77Q72 65 62 60Z')
            + path('M13 30L53 43V54L13 66Z', CREAM) + circle(53,48,8,CREAM),
        'PageDown': path('M24 43C17 24 31 14 46 15C58 15 67 26 65 41L56 48H29Z', CREAM)
            + path('M31 48H56V53H47V77H58V81H26V77H36V53H31Z M58 78H75L71 68L68 72L65 69Z')
            + line('M18 82H83', INK, 3)
    }
    return centered(art[code], aspect) if code in art else None


def modifier_icon(code, aspect):
    """Small, upper-left printed marks; modifier captions fit below these."""
    ink = 'currentColor'
    if code == 'Tab':
        art = line('M4 8H50M50 4V13M9 23H53M6 18V27', ink, 2.4) + path('M37 3L49 8L37 13Z M20 18L8 23L20 28Z', ink)
    elif code == 'CapsLock':
        art = path('M3 7H15V22H3Z M21 7H26V22H21Z M33 7H45V10H37V14H33Z M46 14H49V22H38V19H46Z', ink)
    elif code in ('ShiftLeft', 'ShiftRight'):
        art = path('M2 17L13 3L24 17H17V24H9V17Z M8 27H18V30H8Z', ink)
    elif code == 'MetaLeft':
        art = path('M0 5H10V15H0Z M13 5H24V15H13Z M0 18H10V28H0Z M13 18H24V28H13Z', ink)
    elif code == 'AltLeft':
        art = path('M1 5H16V21H1Z', ink) + line('M16 12H37M36 6H46V17H36Z', ink, 3)
    elif code == 'Fn':
        art = line('M2 6H28M2 13H28M2 20H28', ink, 2.6)
    elif code == 'Insert':
        art = line('M4 17V27H34V17', ink, 2.4) + path('M15 2H23V12H30L19 22L8 12H15Z', ink)
    elif code == 'Delete':
        art = path('M2 16Q2 4 14 4H24V28H14Q2 28 2 16Z', ink) + circle(15,15,3,RED)
        for i in range(7):
            art += circle(30+i%3*5, 7+(i//3)*6, 1.5, ink)
    else:
        return ''
    return f'<g transform="translate({min(11,aspect*9):.2f} 10)">{art}</g>'
