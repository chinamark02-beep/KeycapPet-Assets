"""Legend coordinates refer to the crown. No typeface is needed to display the SVGs."""
from press import glyph, g, p, l, box, circle
from emblems import RED, BLUE, INK, IVORY


def type_path(word, x, top, height, color=INK, limit=240, *, font='Arial', bold=True,
              weight=0, center=False):
    d, w, h = glyph(word, font, bold)
    sy = height / h
    sx = min(sy, limit / w)
    if center:
        x -= sx * w / 2
    extra = f' stroke="{color}" stroke-width="{weight}" stroke-linejoin="round"' if weight else ''
    body = f'<path d="{d}" fill="{color}" fill-rule="evenodd"{extra}/>'
    return g(body, f'translate({x:.3f} {top:.3f}) scale({sx:.6f} {sy:.6f})')


def small(word, x, baseline, color=INK, limit=200, centre=False):
    # A fixed baseline allows "Échap" and "Fin" to share the same cap height.
    height = 20
    if any(ch in 'Ééèêàôîï' for ch in word):
        height += 4
    extra = 5.5 if any(ch in 'pjgyq' for ch in word) else 0
    return type_path(word, x, baseline-height, height+extra, color, limit,
                     font='Segoe UI Semibold', center=centre, bold=False, weight=1.1)


def dart(x, y, direction, color=INK, scale=1, enter=False):
    path = ('M0 0L22 -12L16 -2.6H54V-15H59V2.6H16L22 12Z' if enter else
            'M0 0L26 -13L18 -2.5H53V2.5H18L26 13Z')
    angle = dict(Left=0, Right=180, Up=90, Down=-90)[direction]
    return g(p(path, color), f'translate({x} {y}) rotate({angle}) scale({scale})')


# Order is upper right (blue), lower right (red). Empty corners remain empty.
ALPHA = {
    'Q': ('Æ', 'æ'), 'W': ('Â', 'â'), 'E': ('¢', '€'), 'R': ('Ê', 'ê'),
    'T': ('Þ', 'þ'), 'Y': ('Ÿ', 'ÿ'), 'U': ('Û', 'û'), 'I': ('Î', 'î'),
    'O': ('Œ', 'œ'), 'P': ('Ô', 'ô'), 'A': ('Ä', 'ä'), 'S': ('”', 'ß'),
    'D': ('Ë', 'ë'), 'F': ('’', '‘'), 'G': ('¥', '’'), 'H': ('Ð', 'ð'),
    'J': ('Ü', 'ü'), 'K': ('Ï', 'ï'), 'L': ('Ł', 'ł'), 'Z': ('“', '«'),
    'X': ('”', '»'), 'C': ('®', '©'), 'V': ('←', '␣'), 'B': ('↑', '↓'),
    'N': ('→', '¬'), 'M': ('…', '¿')
}
PUNCT = {
    'Backquote': ('', ''), 'Digit1': ('◌̧', '◌̌'), 'Digit2': ('É', '~'), 'Digit3': ('', '"'),
    'Digit4': ('—', '{'), 'Digit5': ('–', '['), 'Digit6': ('-', '¦'), 'Digit7': ('È', chr(96)),
    'Digit8': ('™', '\\'), 'Digit9': ('Ç', '^'), 'Digit0': ('À', '@'),
    'Minus': ('≠', ']'), 'Equal': ('±', '}'), 'BracketLeft': ('◌̈', '◌̃'),
    'BracketRight': ('Ø', 'ø'), 'Backslash': ('◌̄', '◌̀'), 'Semicolon': ('Ö', 'ö'),
    'Quote': ('Ù', 'ö'), 'Comma': ('·', '×'), 'Period': ('⁄', '÷'), 'Slash': ('−', '¡')
}


def accent(char, color):
    # Broken rings indicate combining accents. Draw the marks and the ring separately.
    y = -6 if char == '◌̧' else 5
    guide = (f'<circle cx="0" cy="{y}" r="10.3" fill="none" stroke="{color}" '
             'stroke-dasharray="2.3 2.68" stroke-width="2.4" stroke-linecap="round"/>')
    marks = {
        '◌̧': l('M0 5L-2 8C7 6 4 16 -3 14', color, 3.2),
        '◌̌': l('M-6 -15L0 -10L6 -15', color, 3.6),
        '◌̈': circle(-4.6, -12, 2.6, color) + circle(4.6, -12, 2.6, color),
        '◌̃': l('M-7 -11C-3 -18 3 -6 7 -13', color, 3.2),
        '◌̄': box(-6.2, -14.2, 12.4, 3.9, color),
        '◌̀': l('M-4 -15L3 -10', color, 3.7)
    }
    return guide + marks[char]


def space_mark(color):
    return p('M-16 -6H-8L-5 2H5L8 -6H16V-2H11L8 6H-8L-11 -2H-16Z', color)


def sub(char, x, y, color):
    if not char:
        return ''
    if char.startswith('◌'):
        shape = accent(char, color)
    elif char == '␣':
        shape = space_mark(color)
    elif char in '↑↓←→':
        angle = {'↑': 90, '↓': -90, '←': 0, '→': 180}[char]
        shape = g(p('M-16 0L-4 -8L-6 -2.2H15V2.2H-6L-4 8Z', color), f'rotate({angle})')
    elif char in '−–—-':
        width = {'—': 32, '–': 21, '−': 23, '-': 12}[char]
        shape = box(-width / 2, -2.1, width, 4.2, color)
    elif char in ('⁄', '\\'):
        shape = l('M-10 12L10 -12' if char == '⁄' else 'M-9 -13L9 13', color, 4.3)
    elif char in ('·', '…'):
        shape = ''.join(circle(i, 0, 3.1, color) for i in ([0] if char == '·' else [-11, 0, 11]))
    elif char == '¦':
        shape = box(-2, -16, 4, 13, color) + box(-2, 3, 4, 13, color)
    else:
        # Fit the actual printed extent. Accents are allowed above the cap line.
        height = 32 if char in 'ÂÊŸÛÎÔÄËÜÏÉÈÇÀÖÙ' else 26
        if char in 'æœø': height = 20
        if char in '“”‘’"': height = 13
        if char in '~' + chr(96): height = 7
        if char in '™^': height = 15
        if char in '¬': height = 10
        if char in '«»±×÷': height = 22
        if char in '{}[]@þÿß': height = 31
        if char in 'ÄËÜÏÖÂÊŸÛÎÔÉÈÀÙ': y -= 2
        if char in '{}[]': y += 2
        if char in 'ÿßþ': y += 3
        width = 32 if char in 'ÆæŒœ™@' else 28
        if char in '‘’': width = 10
        if char in '“”': width = 20
        if char in '«»': width = 17
        shape = type_path(char, 0, -height/2, height, color, width, center=True,
                          bold=False, weight=2.7 if char not in '®©' else 2.0)
    return g(shape, f'translate({x} {y})')


def capital(ch):
    primary = type_path(ch, 9, 10, 35 if ch == 'Q' else 33, limit=44 if ch in 'WM' else 36)
    top, bottom = ALPHA[ch]
    x = 79 if ch in 'WMOFJ' else 76
    return primary + sub(top, x, 29, BLUE) + sub(bottom, x, 83, RED)


def pair(code, high, low):
    def draw(W, H):
        top, bottom = PUNCT[code]
        if high == '~':
            a = type_path('~', 10, 22, 12, limit=39)
            b = l('M14 80L21 89', INK, 5.4)
        elif high == '_':
            a, b = box(11, 40, 26, 5, INK), box(11, 82, 20, 5, INK)
        elif high == '+':
            a, b = l('M12 31H35M23.5 20V42', INK, 5), box(11, 77, 24, 5, INK) + box(11, 87, 24, 5, INK)
        elif high == '|':
            a, b = box(12, 11, 5.2, 33, INK), l('M12 70L29 96', INK, 5)
        elif high == ':':
            a = circle(15, 17, 4.4, INK) + circle(15, 35, 4.4, INK)
            b = circle(15, 72, 4.4, INK) + type_path(',', 11, 85, 15)
        elif high == '"':
            a = box(10, 19, 5.2, 15, INK) + box(21, 19, 5.2, 15, INK)
            b = box(15.5, 84, 5.2, 15, INK)
        elif high in '<>':
            a = type_path(high, 10, 15, 22, limit=25)
            b = circle(15, 94, 4.5, INK) if low == '.' else type_path(',', 10, 85, 15)
        elif high == '?':
            a, b = type_path('?', 10, 11, 30, limit=26), l('M11 98L26 69', INK, 6)
        elif high in '{}':
            a = type_path(high, 10, 9, 36, limit=18)
            b = type_path(low, 10, 64, 35, limit=16)
        else:
            top_height = 17 if high in '^*' else 29
            a = type_path(high, 11, 18, top_height, limit=33)
            b = type_path(low, 11, 70, 28, limit=29)
        return a + b + sub(top, W-23, 29, BLUE) + sub(bottom, W-23, 84, RED)
    return draw


def mod(name, color=INK):
    def render(W, H):
        if name == 'Tab':
            return (dart(11, 20, 'Left', color, .92) + dart(58, 89, 'Right', color, .92)
                    + l('M10 10V30M59 79V99', color, 4.4) + small('Tab', 13, 64, color, 48))
        if name == 'CapsLock':
            return small('Verr.Niv.2', 11, 48, color, 123) + small('Caps Lock', 11, 75, color, 127)
        if name == 'Stepped':
            return small('Verr.', 11, 48, color) + small('Niv.2', 11, 77, color)
        if name == 'Shift':
            return (l('M10 56L34 31L57 56H45V78H23V56Z', color, 4)
                    + small('Niveau 2', 69, 49, color, 109) + small('Shift', 69, 77, color))
        if name == 'Backspace':
            return (dart(15, 58, 'Left', color, .69) + small('Suppr', 74, 46, color, 91)
                    + small('arrière', 74, 81, color, 91))
        if name == 'Enter':
            return (dart(9, 55, 'Left', color, 1, True) + small('Entrée', 86, 47, color, 84)
                    + small('Enter', 86, 77, color, 75))
        if name in ('ISO', 'PadEnter'):
            x, base = (66, 64) if name == 'ISO' else (8, 120)
            return (small('Entrée', x, base, color, 83) + small('Enter', x, base + 30, color, 75)
                    + dart(x+8, base+79 if name == 'ISO' else base+61, 'Left', color, 1.05, True))
        if name in ('Control', 'Alt', 'Alt Gr', 'Ctrl'):
            return small(name, 11, 62, color, W-20)
        if name == 'Échap':
            return small(name, 9, 62, color, 81)
        if name.startswith('F') and name[1:].isdigit():
            return small(name, 10, 62, color)
        lines = name.split('/')
        baseline = 33 if len(lines) == 3 else 59 if name == 'Arrêt/Pause' else 48
        return ''.join(small(t, 10, baseline+31*i, color, 80) for i, t in enumerate(lines))
    return render


def space(kind):
    def draw(W, H):
        result = ''
        if kind != 'blue':
            x = 122 if kind == 6.25 else 81 if kind == 7 else W-215
            result += (small('Espace fine', x+71, 29, RED, 143, True)
                       + small('insécable', x+71, 61, RED, 133, True)
                       + l(f'M{x+158} 33q15 -4 10 -24m-7 6l7 -7l8 7', RED, 3.6))
        if kind != 'red':
            x = W-282
            result += small('Espace insécable', x, 62 if kind != 'blue' else 52, BLUE, 212)
            result += g(space_mark(BLUE), f'translate({W-41} {57 if kind != "blue" else 47})')
        return result
    return draw
