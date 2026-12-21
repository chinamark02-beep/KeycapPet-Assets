"""Rounded Latin strokes and kana outlines for the TUTKEYS Yakeylt print."""
from press import circle, g, glyph, l, p

RED = '#B42B30'
IVORY = '#F4E3CC'

# Width followed by the pen path. Cap line 0, x-height 19 and baseline 28.
# The full-size alphas, function row and secondary legends share these strokes.
OVAL = 'M13 0C5 0 0 5.7 0 14S5 28 13 28 26 22.3 26 14 21 0 13 0Z'
BOWL = 'M16 18.5C16 13 13 9 8 9S0 13 0 18.5 3 28 8 28 16 24 16 18.5Z'
LATIN = {
    'A': (24, 'M0 28L12 0 24 28M4 19H20'),
    'B': (21, 'M0 0V28H12Q21 28 21 20.5T12 13.5H0M0 0H12Q19.7 0 19.7 6.7T12 13.5'),
    'C': (23, 'M23 5C21 2 17.5 0 13 0 5 0 0 5.7 0 14S5 28 13 28C17.5 28 21 26 23 23'),
    'D': (23, 'M0 0H10C18 0 23 5 23 14S18 28 10 28H0Z'),
    'E': (20, 'M20 0H0V28H20M0 13.5H18'),
    'F': (20, 'M20 0H0V28M0 13.5H17.5'),
    'G': (24, 'M22.5 5C20 1 16.5 0 13 0 5 0 0 5.7 0 14S5 28 13 28Q21 28 24 22V14H14'),
    'H': (21, 'M0 0V28M0 13.5H21M21 0V28'),
    'I': (0, 'M0 0V28'),
    'J': (16, 'M16 0V19Q16 28 8 28 1 28 0 21'),
    'K': (21, 'M0 0V28M21 0L0 19M9 11L21 28'),
    'L': (19, 'M0 0V28H19'),
    'M': (26, 'M0 28V0L13 21 26 0V28'),
    'N': (22, 'M0 28V0L22 28V0'),
    'O': (26, OVAL),
    'P': (20, 'M0 28V0H11Q20 0 20 8T11 16H0'),
    'Q': (26, OVAL+'M17 20L25 29'),
    'R': (21, 'M0 28V0H11Q20 0 20 8T11 16H0M13 16L21 28'),
    'S': (21, 'M20 4C16 -2 1 -1.5 1 6.5 1 16 21 10.5 21 20.7 21 29.6 5 30.5 0 23'),
    'T': (22, 'M0 0H22M11 0V28'),
    'U': (22, 'M0 0V17Q0 28 11 28T22 17V0'),
    'V': (24, 'M0 0L12 28 24 0'),
    'W': (32, 'M0 0L8 28 16 0 24 28 32 0'),
    'X': (21, 'M0 0L21 28M21 0L0 28'),
    'Y': (23, 'M0 0L11.5 15 23 0M11.5 15V28'),
    'Z': (22, 'M0 0H22L0 28H22'),
    '0': (20, 'M10 0C3 0 0 6 0 14S3 28 10 28 20 22 20 14 17 0 10 0Z'),
    '1': (7, 'M0 6L7 0V28'),
    '2': (18, 'M0 6C2 -3 18 -2 18 6.5 18 14 3 17 0 28H18'),
    '3': (18, 'M1 5C4 -2 17 -2 17 6.5Q17 13 8 13Q18 13 18 20C18 29 4 31 0 23'),
    '4': (20, 'M15 28V0L0 18.5H20'),
    '5': (19, 'M18 0H3L1 13C8 8 19 10 19 19 19 29 6 31 0 24'),
    '6': (19, 'M18 3C8 -5 0 3 0 15Q0 28 10 28C22 28 22 11 10 11Q3 11 .5 17'),
    '7': (19, 'M0 0H19Q9 12 6 28'),
    '8': (19, 'M9.5 13C-1 13 -1 0 9.5 0S20 13 9.5 13ZM9.5 13C-3 13 -3 28 9.5 28S22 13 9.5 13Z'),
    '9': (19, 'M1 25C11 33 19 25 19 13Q19 0 9 0C-3 0 -3 17 9 17Q16 17 18.5 11'),
    'a': (16, 'M1 11C8 7 16 8 16 15V28M16 18C7 16 0 17 0 23S11 30 16 24'),
    'b': (16, BOWL+'M0 0V28'),
    'c': (15, 'M15 12C10 6 0 9 0 18.5S10 31 15 25'),
    'd': (16, BOWL+'M16 0V28'),
    'e': (16, 'M0 18H16C16 6 0 5 0 18.5Q0 28 9 28Q13 28 15 25.5'),
    'f': (11, 'M11 0Q3 -1 3 6V28M0 9H10'),
    'g': (16, BOWL+'M16 9V28C16 38 6 38 1 34'),
    'h': (16, 'M0 0V28M0 16C1 7 16 6 16 16V28'),
    'i': (0, 'M0 9V28M0 .5V.6'),
    'k': (15, 'M0 0V28M0 22L14 9M7 16L15 28'),
    'l': (0, 'M0 0V28'),
    'm': (26, 'M0 9V28M0 15C2 7 13 7 13 15V28M13 15C15 7 26 7 26 15V28'),
    'n': (16, 'M0 9V28M0 16C1 7 16 6 16 16V28'),
    'o': (16, BOWL),
    'p': (16, BOWL+'M0 9V36'),
    'r': (10, 'M0 9V28M0 18Q1 9 10 9'),
    's': (14, 'M13 11C9 8 1 8 1 13.5 1 19.5 14 16.5 14 23 14 29 4 29 0 26'),
    't': (10, 'M3 3V23Q3 29 10 27.5M0 9H10'),
    'u': (16, 'M16 9V28M16 21C15 30 0 31 0 21V9'),
    ' ': (4, ''),
}


def roman(word, x, y, ink=RED, scale=.59, width=None, weight=5.10, spacing=9):
    """Place a word by the top left of the printed strokes."""
    advance = weight
    paths = []
    for char in word:
        size, d = LATIN[char]
        if d:
            paths.append(g(l(d, ink, weight), f'translate({advance-weight/2} {weight/2})'))
        advance += size + spacing
    sx = width / (advance-spacing) if width else scale
    return g(''.join(paths), f'translate({x} {y}) scale({sx:.5f} {scale})')


def outline(char, x, y, scale, ink=RED):
    """Keep a common em for kana, including the smaller upper-right variants."""
    d, w, h = glyph(char, 'Yu Gothic Medium', False)
    body = (f'<path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="2.1" '
            'stroke-linejoin="round" fill-rule="evenodd"/>')
    return g(body, f'translate({x-w*scale/2:.3f} {y-h*scale/2:.3f}) scale({scale})')


ALPHA = {
    **dict(zip('QWERTYUIOP', 'た て ぃい す か ん な に ら せ'.split())),
    **dict(zip('ASDFGHJKL', 'ちとしはきくまのり')),
    **dict(zip('ZXCVBNM', 'っつ さ そ ひ こ み も'.split())),
}


def alpha(ch):
    kana = ALPHA[ch]
    art = roman(ch, 14.5, 11, scale=1.06, weight=5.3)
    if len(kana) == 2:
        art += outline(kana[0], 79, 35, .389)
    return art + outline(kana[-1], 76, 84, .393)


# The small kana in the top right of the digit row indicate shifted input.
# Values in each tuple run clockwise from upper left, with lower left last.
SYMBOLS = {
    'Backquote': ('~', '', 'ろ', chr(96)),
    **{'Digit'+ch: (upper, small, kana, ch)
       for ch, upper, small, kana in zip('1234567890', '!@#$%^&*()',
                                         ['', '', 'ぁ', 'ぅ', 'ぇ', 'ぉ', 'ゃ', 'ゅ', 'ょ', 'を'],
                                         'ぬふあうえおやゆよわ')},
    'Minus': ('_', '', 'ほ', '-'), 'Equal': ('+', '', 'へ', '='),
    'BracketLeft': ('{', '「', '゛', '['), 'BracketRight': ('}', '」', '゜', ']'),
    'Backslash': ('|', '', 'む', '\\'),
    'Semicolon': (':', '', 'れ', ';'), 'Quote': ('"', '', 'け', "'"),
    'Comma': ('<', '、', 'ね', ','), 'Period': ('>', '。', 'る', '.'),
    'Slash': ('?', '・', 'め', '/'), 'Angle': ('>', '', '', '<')
}


def punctuation(name, ink=RED):
    def draw(w, h):
        top, right, kana, bottom = SYMBOLS[name]
        def stroke(d, width=3.5):
            return l(d, ink, width)
        def ring(x, y, r=4):
            return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ink}" stroke-width="3.1"/>'
        shapes = {
            '~': 'M15 38Q19 31 26 36T38 34', chr(96): 'M16 82L23 89',
            '!': 'M16 28V40M16 47V47.5',
            '#': 'M23 27L17 48M34 27L28 48M16 34H38M14 42H36',
            '$': 'M32 31C27 26 17 28 17 33S33 35 33 42C33 47 21 49 16 44M24.5 25V50',
            '^': 'M15 36L26 27 37 36',
            '*': 'M25 31V47M17 37L33 42M17 42L33 37',
            '(': 'M20 25Q13 37.5 20 50', ')': 'M16 25Q23 37.5 16 50',
            '_': 'M16 46H38', '-': 'M16 88H31',
            '+': 'M16 40H31M23.5 32.5V47.5', '=': 'M16 84H31M16 92H31',
            '{': 'M24 20Q18 20 18 25V29Q18 33 14 33Q18 33 18 37V41Q18 46 24 46',
            '}': 'M15 20Q21 20 21 25V29Q21 33 25 33Q21 33 21 37V41Q21 46 15 46',
            '[': 'M23 69H15V92H23', ']': 'M15 69H23V92H15',
            '|': 'M15 23V43', '\\': 'M15 70L27 90',
            '"': 'M15 27V35M23 27V35', "'": 'M19 71V79',
            '<': 'M29 27L15 36 29 45', '>': 'M15 27L29 36 15 45',
            '?': 'M14 30C14 23 27 22 27 30Q27 34 21 37V39M21 46V46.5',
            '/': 'M15 90L29 70',
        }
        extras = {
            '%': ring(19, 31)+ring(32, 44)+stroke('M17 47L34 28'),
            '@': stroke('M32 32L30 42C37 48 43 32 34 27C23 21 10 30 14 42Q17 51 30 48'
                        'M31 33C21 27 16 44 24 44Q29 44 31 36', 2.9),
            '&': stroke('M33 37C29 49 16 51 16 43 16 38 28 36 28 31 28 25 19 26 19 31Q19 36 34 48', 3.15),
            ':': circle(17, 29, 2.9, ink)+circle(17, 43, 2.9, ink),
            ';': circle(17, 72, 2.9, ink)+circle(17, 85, 2.9, ink)+stroke('M18 85Q18 90 15 91', 2.3),
            '.': circle(17, 87, 2.9, ink), ',': circle(17, 86, 2.9, ink)+stroke('M18 86Q18 91 15 92', 2.3),
        }
        out = extras[top] if top in extras else stroke(shapes[top])
        if bottom.isdigit():
            out += roman(bottom, 14, 76, ink, .716, weight=4.9)
        elif bottom == '<':
            out += g(stroke(shapes[bottom]), 'translate(0 46)')
        else:
            out += extras[bottom] if bottom in extras else stroke(shapes[bottom])
        if right in ('「', '」', '、', '。', '・'):
            out += {'「': stroke('M89 24H79V46'), '」': stroke('M89 24V46H79'),
                    '、': stroke('M83 42L88 46'), '。': ring(85, 42),
                    '・': circle(85, 36, 3.2, ink)}[right]
        elif right:
            out += outline(right, 79, 36, .354 if right == 'を' else .38, ink)
        if kana == '゜':
            out += ring(84, 81)
        elif kana == '゛':
            out += stroke('M78 80L81 84M83 77L86 81', 3)
        elif kana:
            out += outline(kana, w-24, 84, .393, ink)
        return out
    return draw
