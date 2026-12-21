"""FBB Red Alert. Draw only the ink, in nominal 100 × 115 crown coordinates."""
from press import g, glyph, p, l, circle, box

RED = '#9d0e1b'
WHITE = '#fff6e6'


def outline(word, x, y, width, height, color=RED, font='Arial', bold=True):
    """Convert a word to cubic outlines and fit it to the observed ink bounds."""
    path, w, h = glyph(word, font, bold)
    return g(p(path, color),
             f'translate({x} {y}) scale({width/w:.6f} {height/h:.6f})')


def single(ch):
    # The number pad uses larger numerals than the main row.
    widths = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
                      [33, 29, 31, 30, 26, 25, 33, 29, 7, 23, 31, 25, 35,
                       29, 34, 28, 35, 31, 28, 29, 29, 33, 43, 32, 31, 28,
                       25, 16, 25, 25, 27, 25, 25, 25, 25, 25]))
    return outline(ch, 11.5 if ch != 'I' else 12.5, 8, widths[ch], 36 if ch == 'Q' else 33)


def heart(color):
    return p('M0 11 C-2 8 -14 0 -14 -6 C-14 -14 -5 -16 0 -10 '
             'C5 -16 14 -14 14 -6 C14 0 2 8 0 11Z', color)


def digit(top, bottom):
    if top == '~':
        return (p('M10 36 C13 20 22 16 34 24 C42 29 46 28 49 19 L54 21 '
                  'C51 36 43 40 31 32 C23 27 18 27 15 37Z', WHITE)
                + p('M11 79 H19 L25 90 H19Z', WHITE))
    if top == '_':
        return box(10, 40, 25, 4.6, WHITE) + box(11, 83, 21, 5, WHITE)
    if top == '+':
        return (box(11, 26, 23, 4.8, WHITE) + box(20, 17, 4.8, 23, WHITE)
                + box(11, 78, 23, 4.6, WHITE) + box(11, 87, 23, 4.6, WHITE))
    ink = outline(bottom, 12, 69, 14 if bottom == '1' else 21, 27, WHITE)
    if top == '@':
        ink += g(heart(WHITE), 'translate(78 85) scale(1 .94)')
    if top == '^':
        return ink + p('M10 35 L19 16 H24 L33 35 H27 L21.5 22 L16 35Z', WHITE)
    if top == '*':
        return ink + l('M21 16V35 M12.5 21L29.5 30 M12.5 30L29.5 21', WHITE, 4.5)
    x, y, w, h = {'!': (14, 17, 6, 27), '@': (9, 16, 30, 29),
                  '#': (10, 16, 24, 26), '$': (11, 16, 20, 31), '%': (10, 16, 28, 26),
                  '&': (10, 16, 24, 26), '(': (15, 15, 11, 28), ')': (15, 15, 11, 28)}[top]
    return ink + outline(top, x, y, w, h, WHITE)


def pipe(c=RED):
    return box(13, 6, 5, 43, c) + p('M11 65 H17 L29 95 H23Z', c)


def punctuation(code):
    if code in ('BracketLeft', 'BracketRight'):
        ink = (outline('{', 9, 5, 16, 43) + p('M11 61H26V66H17V97H26V102H11Z', RED))
        return ink if code == 'BracketLeft' else g(ink, 'translate(36 0) scale(-1 1)')
    if code == 'Backslash':
        return pipe()
    comma = p('M13 83H20V89 Q20 96 13 99V95Q16 94 16 90H13Z', RED)
    dot = box(13, 83, 7, 7, RED, 1)
    if code == 'Semicolon':
        return box(13, 15, 7, 7, RED, 1) + box(13, 33, 7, 7, RED, 1) + box(13, 71, 7, 7, RED, 1) + comma
    if code == 'Quote':
        return p('M11 19H17L16 31H12Z M20 19H26L25 31H21Z M15 81H21L20 93H16Z', RED)
    if code in ('Comma', 'Period'):
        less = p('M10 23L33 12V18L17 25L33 32V38L10 27Z', RED)
        return less + comma if code == 'Comma' else g(less, 'translate(43 0) scale(-1 1)') + dot
    if code == 'Slash':
        # The lower slash doubles as the slanted mouth of the puzzled face.
        return (outline('?', 66, 8, 21, 31) +
                '<ellipse cx="24" cy="54" rx="4.7" ry="8" fill="' + RED + '"/>'
                '<ellipse cx="58" cy="54" rx="4.7" ry="8" fill="' + RED + '"/>'
                + l('M26 88 Q35 76 49 75', RED, 5.8))
    raise ValueError(code)


def label(word, c=RED):
    if word in ('PageUp', 'PageDown'):
        return (outline('Page', 10, 39, 60, 22, c)
                + outline('UP' if word == 'PageUp' else 'DN', 10, 67, 37, 18, c))
    if word.startswith('F') and word[1:].isdigit():
        width = 28 if word == 'F1' else 31 if len(word) == 2 else 45
        return outline(word, 15, 38, width, 18.5, c)
    widths = {'Esc': 43, 'PrtSc': 66, 'Scroll': 72, 'Pause': 75,
              'Insert': 69, 'Home': 71, 'Delete': 77, 'End': 44,
              'Control': 88, 'Super': 71, 'Alt': 32, 'Func': 59, 'Fn': 31, 'Ctrl': 43}
    return outline(word, 10.5, 39, widths[word], 23 if word == 'Super' else 18.5, c)


def indicator(word, c=RED):
    return (circle(23, 23, 10.5, c)
            + outline(word, 11, 75, 78 if word == 'Delete' else 47, 18.5, c))


def shift():
    return l('M13 51L36 27L59 51H47V73H25V51Z', RED, 4.7)


def caps():
    return (l('M25 45V41 A13 13 0 0 1 51 41V45 M14 45H62 '
              'C60 58 51 66 38 66S16 58 14 45Z', RED, 4.6)
            + circle(38, 54, 3.6, RED))


def left_tip(x, y, c=RED, scale=1):
    return g(p('M0 0L24 -12L17 0L24 12Z', c),
             f'translate({x} {y}) scale({scale})')


def tab():
    return (left_tip(13, 44, scale=.9) + box(24, 41.5, 36, 5, RED) + box(11, 34, 4, 20, RED)
            + g(left_tip(13, 44, scale=.9) + box(24, 41.5, 36, 5, RED)
                + box(11, 34, 4, 20, RED), 'translate(71 115) rotate(180)'))


def arrow(direction):
    rot = {'Left': 0, 'Right': 180, 'Up': 90, 'Down': -90}[direction]
    return g(left_tip(-26, 0, scale=1.06) + box(-11, -2.6, 37, 5.2, RED),
             f'translate(36 32) rotate({rot})')


def backspace(small=False):
    if small:
        return (left_tip(10, 18, scale=.66) + box(20, 16.1, 17, 3.8, RED)
                + outline('Backspace', 11, 76, 133, 23))
    return (left_tip(17, 28, WHITE, .69) + box(28, 26, 16, 4, WHITE)
            + outline('Backspace', 51, 17, 128, 23, WHITE)
            + outline('Clear', 17, 77, 65, 19, WHITE))


def enter(kind='ansi'):
    if kind == 'iso':
        return left_tip(54, 234) + l('M66 234H159V15', RED, 4.8)
    if kind == 'pad':
        return (outline('Enter', 16, 104, 64, 18) + left_tip(15, 147)
                + l('M28 147H77V132', RED, 4.7))
    return left_tip(16, 55) + l('M30 55H274V39', RED, 4.7)


def operators():
    return [
        outline('Num', 19, 24, 55, 18, WHITE) + outline('Lock', 19, 70, 60, 18, WHITE),
        p('M10 71 L23 42 H29 L16 71Z', WHITE),
        p('M10 49L14 45L21 52L28 45L32 49L25 56L32 63L28 67L21 60L14 67L10 63L17 56Z', WHITE),
        box(11, 54, 23, 5, WHITE)
    ]
