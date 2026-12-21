"""Yakeylt cream keys and the red inverse-print supplement, in sheet order."""
from collections import Counter
import json
from pathlib import Path

from lettering import ALPHA, IVORY, RED, SYMBOLS, alpha, punctuation, roman
from press import arrows, box, circle, g, l, letters, nav, pad, pairs, tsangan

ROOT = Path(__file__).resolve().parent
NAV_X, PAD_X = 15.6, 19.15
NUM_Y, EXTRA_Y, RED_Y = 1.5, 8.2, 13.84
NAV = dict(zip(nav, ['Insert', 'Home', 'Pg Up', 'Delete', 'End', 'Pg Dn']))


def dart(x, y, direction='Left', scale=1, length=50, turn=0, ink=RED):
    head = '<path d="M0 0L26 -11.5 20 0 26 11.5Z" fill="{0}" stroke="{0}" stroke-width="2.3" stroke-linejoin="round"/>'.format(ink)
    shaft = l(f'M16 0H{length}' + (f'V{-turn}' if turn else ''), ink, 4.15)
    angle = dict(Left=0, Right=180, Up=90, Down=-90)[direction]
    return g(head+shaft, f'translate({x} {y}) rotate({angle}) scale({scale})')


def word(label, ink=RED):
    return roman(label, 11, 48, ink)


def back(ink):
    return dart(23, 57, scale=.975, length=45, ink=ink)+roman('Backspace', 74, 47, ink,.626,weight=5.55,spacing=8.1)


def stack(top, bottom, ink=RED):
    return roman(top, 11, 32, ink)+roman(bottom, 11, 63, ink)


def shift():
    return l('M15 56L34 36 54 56H44V77H24V56Z', RED, 4.15)+roman('Shift', 65, 47, scale=.635, weight=5.55)


def cross(ink):
    return g(box(-8.4, -26, 16.8, 52, ink, 4.5)+box(-26, -8.4, 52, 16.8, ink, 4.5),
             'translate(50 57.5) rotate(45)')


def emblem():
    # The stamp between the X and the navigation keys is partially blurred
    # in the sheet. Trace the outer ring and visible angular contours only.
    return ('<circle cx="50" cy="57.5" r="31.5" fill="none" stroke="'+RED+'" stroke-width="3.1"/>'
            +l('M25 78L38 70 30 63 39 59 38 39 55 50 66 38 70 56 80 65'
               'M33 82Q41 64 68 56M39 75L41 87M48 69L51 88M54 64L64 85', RED, 3.1))


def operators(ink):
    return [
        ('Num', word('Num', ink)),
        ('÷', l('M12 57H34', ink, 3.6)+circle(23, 47, 2.8, ink)+circle(23, 67, 2.8, ink)),
        ('×', l('M13 49L30 66M13 66L30 49', ink, 3.5)),
        ('−', l('M13 57H35', ink, 3.5))
    ]


def digit(ch):
    art = circle(14, 32, 3.1, RED) if ch == '.' else roman(ch, 11, 12, scale=1.06, weight=5.3)
    second = {'7': 'Home', '9': 'Pg Up', '1': 'End', '3': 'Pg Dn', '0': 'Insert', '.': 'Delete'}
    compass = {'8': (75, 53, 'Up'), '4': (39, 70, 'Left'),
               '6': (86, 70, 'Right'), '2': (75, 95, 'Down')}
    if ch in second:
        return (art+roman(second[ch], 11, 76), ch+' / '+second[ch])
    if ch in compass:
        return (art+dart(*compass[ch], scale=.85), ch+' / '+compass[ch][-1])
    return art, ch


def add_base(kit):
    first = len(kit.keys)

    def add(code, row, x, y, art, label, w=1, h=1, section='base', shape='standard', color='cream'):
        end = kit.add(code, row, x, y, color, art, w, h, shape, section, label)
        kit.keys[-1].update(source='sheet', profile=f'Cherry R{5-row}', finish='PBT dye-sublimation')
        return end

    def symbol(name, row, x, y, w=1, code=None, section='base', color='cream'):
        hi, small, kana, lo = SYMBOLS[name]
        end = add(code or name, row, x, y, punctuation(name, RED if color == 'cream' else IVORY),
                  (hi+lo+' '+small+kana).strip(), w, section=section, color=color)
        if small or kana:
            kit.keys[-1]['sublegends'] = dict(upperRight=small, lowerRight=kana)
        return end

    def character(ch, row, x, y, code=None, section='base'):
        kana = ALPHA[ch]
        end = add(code or 'Key'+ch, row, x, y, alpha(ch), ch+' '+kana, section=section,
                  shape='homing' if ch in 'FJ' and section == 'base' else 'standard')
        kit.keys[-1]['sublegends'] = dict(upperRight=kana[:-1], lowerRight=kana[-1])
        return end

    add('Escape', 4, 0, 0, word('Esc'), 'Esc')
    for j in range(12):
        label = f'F{j+1}'
        add(label, 4, 2+j+.5*(j//4), 0, word(label), label)
    for i, (code, label) in enumerate([('PrintScreen', 'Print'), ('ScrollLock', 'Scroll'), ('Pause', 'Pause')]):
        add(code, 4, NAV_X+i, 0, word(label), label)
    for j, (code, _, _) in enumerate(pairs):
        symbol(code, 4, j, NUM_Y)
    add('Backspace', 4, 13, NUM_Y, back(RED), 'Backspace', 2)
    for i, code in enumerate(nav):
        label = NAV[code]
        add(code, 4-i//3, NAV_X+i%3, NUM_Y+i//3, word(label), label)

    tab = (dart(14, 29, scale=.93)+dart(61, 86, 'Right', .93)+roman('Tab', 13, 48)
           + l('M13 18V40M62 75V97', RED, 3.5))
    add('Tab', 3, 0, NUM_Y+1, tab, 'Tab', 1.5)
    add('CapsLock', 2, 0, NUM_Y+2, word('Caps Lock'), 'Caps Lock', 1.75)
    enter = dart(18, 57, length=82, turn=16)+roman('Enter', 111, 48)
    add('Enter', 2, 12.75, NUM_Y+2, enter, 'Enter', 2.25)
    add('ShiftLeft', 1, 0, NUM_Y+3, shift(), 'Shift', 2.25)
    add('ShiftRight', 1, 12.25, NUM_Y+3, shift(), 'Shift', 2.75)
    suffix = [('BracketLeft', 'BracketRight', 'Backslash'), ('Semicolon', 'Quote'), ('Comma', 'Period', 'Slash')]
    for i, (row_letters, x) in enumerate(letters):
        for ch in row_letters:
            x = character(ch, 3-i, x, NUM_Y+1+i)
        for name in suffix[i]:
            x = symbol(name, 3-i, x, NUM_Y+1+i, 1.5 if name == 'Backslash' else 1)
        assert x == (15, 12.75, 12.25)[i]
    for direction, dx, dy in arrows:
        tip = dict(Up=(28, 11), Left=(12, 51), Down=(28, 62), Right=(62, 51))[direction]
        add('Arrow'+direction, 1, NAV_X+dx, NUM_Y+3+dy, dart(*tip, direction), direction)

    mods = ['ControlLeft', 'MetaLeft', 'AltLeft', 'Space', 'AltRight', 'MetaRight', 'Fn', 'ControlRight']
    labels = ['Control', 'Code', 'Alt', 'Space', 'Alt', 'Code', 'Fn', 'Control']
    widths = [(i, 6.25 if i == 3 else 1.25) for i in range(8)]
    for row_keys, dy, sec in [(widths, 4, 'base'), (tsangan, 5, 'compat')]:
        x = 0
        for i, width in row_keys:
            code = mods[i]+('Tsangan' if dy == 5 else '')
            x = add(code, 1, x, NUM_Y+dy, None if i == 3 else word(labels[i]), labels[i],
                    width, section=sec, shape='space' if i == 3 else 'standard')
        assert x == 15

    for i, (code, (label, mark)) in enumerate(zip(pad, operators(RED))):
        add(code, 4, PAD_X+i, NUM_Y, mark, label, section='pad')
    for i, digits in enumerate(('789', '456', '123', '0.')):
        for j, ch in enumerate(digits):
            add('Numpad'+('Decimal' if ch == '.' else ch), max(1, 3-i),
                PAD_X+(2 if ch == '.' else j), NUM_Y+i+1, *digit(ch),
                2 if ch == '0' else 1, section='pad', shape='homing' if ch == '5' else 'standard')
    pad_enter = roman('Enter', 11, 111)+dart(18, 157, length=43, turn=16)
    add('NumpadAdd', 3, PAD_X+3, NUM_Y+1, l('M13 133H35M24 122V144', RED, 3.6), '+', 1, 2, 'pad')
    add('NumpadEnter', 1, PAD_X+3, NUM_Y+3, pad_enter, 'Enter', 1, 2, 'pad')
    add('PadMinusR3', 3, PAD_X+4, NUM_Y+1, operators(RED)[3][1], '−', section='compat')
    add('PadPlusR2', 2, PAD_X+4, NUM_Y+2, l('M13 57H35M24 46V68', RED, 3.6), '+', section='compat')
    add('Pad5Extra', 2, PAD_X+5, NUM_Y+2, *digit('5'), section='compat')
    add('Pad0Extra', 1, PAD_X+4, NUM_Y+4, *digit('0'), section='compat')

    def extra(code, row, x, mark, name, width=1, height=1, shape='standard'):
        return add(code, row, x, EXTRA_Y+4-row, mark, name, width, height, 'compat', shape)

    symbol('Backslash', 4, 0, EXTRA_Y, code='PipeR4', section='compat')
    extra('Back1u', 4, 1, stack('Back', 'Space'), 'Back Space')
    extra('F13', 4, 2, word('F13'), 'F13')
    extra('Cross', 4, 3, cross(RED), '×')
    extra('Stamp', 4, 4, emblem(), '圆形徽记')
    extra('Back15u', 3, 0, word('Backspace'), 'Backspace', 1.5)
    extra('ISOEnter', 3, 13.5, roman('Enter', 55, 82)+dart(56, 139, length=43, turn=24),
          'Enter', 1.5, 2, 'iso')
    extra('CapsStepped', 2, 0, stack('Caps', 'Lock'), 'Caps Lock', 1.75, shape='stepped')
    extra('ControlWide', 2, 1.75, roman('Control', 26, 48), 'Control', 1.75)
    extra('FnR2', 2, 3.5, word('Fn'), 'Fn')
    for ch, x in [('F', 4.75), ('J', 7.75), ('B', 6.25)]:
        row = 1 if ch == 'B' else 2
        character(ch, row, x, EXTRA_Y+4-row, ch+'Extra', 'compat')
    # Reserve the ISO cap's full bounding rectangle, including its empty corner.
    symbol('Backslash', 2, 12.5, EXTRA_Y+2, code='PipeR2', section='compat')
    symbol('Backslash', 1, 1.25, EXTRA_Y+3, code='PipeR1', section='compat')
    symbol('Angle', 1, 2.25, EXTRA_Y+3, section='compat')
    for j, label in enumerate(('Ctrl', 'Alt', 'Fn')):
        extra(label+'1', 1, 3.25+j, word(label), label)
    for x, w in [(0, 1.25), (8, 1), (9, 1.75), (10.75, 2), (12.75, 2.25)]:
        extra('Shift'+str(int(100*w)), 1, x, word('Shift') if w == 1 else shift(), 'Shift', w)
    for code, row, dx in [('Delete', 4, 0), ('End', 4, 1), ('PageDown', 4, 2), ('PageUp', 3, 2),
                          ('PageUp', 2, 1), ('PageDown', 2, 2), ('Delete', 1, 1), ('PageDown', 1, 2)]:
        extra(code+f'R{row}', row, NAV_X+dx, word(NAV[code]), NAV[code])
    # x=300 to 675 px on the sheet spans 5.25 pitches. Widths are estimates.
    for x, width in [(0, 2.5), (2.5, 2.75)]:
        add('Split'+str(int(100*width)), 1, x, EXTRA_Y+4, None, 'Space', width, section='space', shape='space')

    def red(code, x, y, art, label, width=1):
        return add('Red'+code, 4, x, y, art, label, width, section='novel', color='red')

    red('Cross', 0, RED_Y, cross(IVORY), '×')
    red('Escape', 1, RED_Y, word('Esc', IVORY), 'Esc')
    symbol('Backslash', 4, 2, RED_Y, code='RedPipeR4', section='novel', color='red')
    red('Back1u', 3, RED_Y, stack('Back', 'Space', IVORY), 'Back Space')
    y = RED_Y+1.06
    for i, (code, _, _) in enumerate(pairs):
        symbol(code, 4, i, y, code='Red'+code, section='novel', color='red')
    red('Backspace', 13, y, back(IVORY), 'Backspace', 2)
    for i, code in enumerate(nav[:3]):
        red(code, 15+i, y, word(NAV[code], IVORY), NAV[code])
    for i, (code, (label, mark)) in enumerate(zip(pad, operators(IVORY))):
        red(code, 18+i, y, mark, label)
    assert Counter(k['section'] for k in kit.keys[first:]) == dict(base=87, pad=17, compat=43, space=2, novel=25)
    write_maps(kit)


def write_maps(kit):
    board_file = ROOT.parents[1]/'keyboards/QK100MK2/3d/studio/layout.json'
    board = json.loads(board_file.read_text('utf-8-sig'))['keys']
    keys = {k['id']: k for k in kit.keys}
    base = {b['code']: b['code'] for b in board}
    base.update(Fn='Fn1', End='EndR4', Delete='DeleteR4', PageUp='PageUpR3', PageDown='PageDownR2')
    red = {code: 'Red'+key if 'Red'+key in keys else key for code, key in base.items()}
    for name, mapping, n_red in [('qk100-map', base, 0), ('red-map', red, 20)]:
        assert len(set(mapping.values())) == len(board) == len(mapping) == 100
        assert sum(keys[key]['color'] == 'red' for key in mapping.values()) == n_red
        for b in board:
            cap = keys[mapping[b['code']]]
            assert (cap['w'], cap['h'], cap['row']) == (b['u'], b['v'], (4, 4, 3, 2, 1, 1)[b['row']]), b['code']
        (kit.folder/(name+'.json')).write_text(json.dumps(mapping, indent=2)+'\n', 'utf8')
