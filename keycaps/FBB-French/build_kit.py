"""Rebuild FBB French from the supplied kitting sheet. Coordinates in pitch units."""
from collections import Counter
from pathlib import Path
import json

from press import Kit, arrows, box, circle, l, letters, nav, pad, pairs, tsangan
from emblems import (BLUE, INK, IVORY, RED, brand, centre, cherries, fleur, menu,
                     penguin, smiling_key, tower, wine)
from legends import ALPHA, PUNCT, capital, dart, mod, pair, small, space, type_path

root = Path(__file__).resolve().parent
palette = dict(cream='#e1dbcf', grey='#aaa799', rouge='#941f21', navy='#113b6e')
kit = Kit(root, 'fbb-french', 'FBB 法语', palette,
          'FBB FRENCH · Design by FBB · © XXKEYCAPS. Redrawn from the supplied sheet.')
kit.doc.update(process='PBT · 热升华', profile='Cherry',
               sources={'sheet': 'FBB法语.png'},
               ink={'black': INK, 'blue': BLUE, 'red': RED, 'ivory': IVORY})


def add(code, row, x, y, color, drawing, label, width=1, height=1,
        section='base', shape='standard', sub=None):
    end = kit.add(code, row, x, y, color, drawing, width, height, shape, section, label)
    k = kit.keys[-1]
    k.update(source='sheet', profile=f'Cherry R{5-row}', finish='PBT dye-sublimation')
    if sub is not None and any(sub):
        k['sublegends'] = dict(upperBlue=sub[0], lowerRed=sub[1])
    return end


def character(ch, x, y, row, code=None, section='base'):
    return add(code or 'Key'+ch, row, x, y, 'cream', capital(ch), ch, section=section,
               shape='homing' if ch in 'FJ' else 'standard', sub=ALPHA[ch])


def punctuation(code, high, low, row, x, y, width=1, alternate=None):
    return add(alternate or code, row, x, y, 'cream', pair(code, high, low),
               high+low, width, section='compat' if alternate else 'base', sub=PUNCT[code])


# The sheet uses R4 for both function keys and the number row.
nav_x = 15.35
pad_x = 18.7
n = 1.36
add('Escape', 4, 0, 0, 'rouge', mod('Échap', IVORY), 'Échap')
for j in range(12):
    key = f'F{j+1}'
    add(key, 4, 2+j+.5*(j//4), 0, 'grey' if 4 <= j < 8 else 'cream', mod(key), key)
for j, (code, word) in enumerate([('PrintScreen', 'Imp/écr/PrtSc'),
                                  ('ScrollLock', 'Arrêt/défil/Scroll'), ('Pause', 'Arrêt/Pause')]):
    add(code, 4, nav_x+j, 0, 'grey', mod(word), word)
for j, (code, high, low) in enumerate(pairs):
    punctuation(code, high, low, 4, j, n)
add('Backspace', 4, 13, n, 'grey', mod('Backspace'), 'Suppr arrière', 2)
after = [
    [('BracketLeft', '{', '['), ('BracketRight', '}', ']'), ('Backslash', '|', '\\')],
    [('Semicolon', ':', ';'), ('Quote', '"', "'")],
    [('Comma', '<', ','), ('Period', '>', '.'), ('Slash', '?', '/')]
]
for j, (chars, x) in enumerate(letters):
    for ch in chars:
        x = character(ch, x, n+1+j, 3-j)
    for code, high, low in after[j]:
        x = punctuation(code, high, low, 3-j, x, n+1+j, 1.5 if code == 'Backslash' else 1)
    assert x == [15, 12.75, 12.25][j]
add('Tab', 3, 0, n+1, 'grey', mod('Tab'), 'Tab', 1.5)
add('CapsLock', 2, 0, n+2, 'grey', mod('CapsLock'), 'Verr.Niv.2 / Caps Lock', 1.75)
add('Enter', 2, 12.75, n+2, 'navy', mod('Enter', IVORY), 'Entrée / Enter', 2.25)
for code, x, w in [('ShiftLeft', 0, 2.25), ('ShiftRight', 12.25, 2.75)]:
    add(code, 1, x, n+3, 'grey', mod('Shift'), 'Niveau 2 / Shift', w)
nav_text = dict(zip(nav, ['Inser/Insert', 'Début/Home', 'PgUp', 'Suppr/Delete', 'Fin/End', 'PgDn']))
for j, code in enumerate(nav):
    word = nav_text[code]
    add(code, 4-j//3, nav_x+j%3, n+j//3, 'grey', mod(word), word)
for direction, x, y in arrows:
    a, b = dict(Left=(11, 45), Up=(28, 12), Down=(28, 62), Right=(61, 45))[direction]
    add('Arrow'+direction, 1, nav_x+x, n+3+y, 'cream', dart(a, b, direction, INK, .94), direction)

# Both bottom rows use a blue fleur on the left and a red fleur on the right.
bottom = ['ControlLeft', 'MetaLeft', 'AltLeft', 'Space', 'AltRight', 'MetaRight', 'Fn', 'ControlRight']
titles = ['Control', 'Fleur de lys bleu', 'Alt', 'Espace fine insécable / Espace insécable',
          'Alt Gr', 'Fleur de lys rouge', 'Menu', 'Control']
base_widths = [(j, 6.25 if j == 3 else 1.25) for j in range(8)]
extra = n+6
for widths, y, section in [(base_widths, n+4, 'base'), (tsangan, extra+4, 'compat')]:
    x = 0
    for j, width in widths:
        ident = bottom[j] + ('Tsangan' if section == 'compat' else '')
        if j == 3:
            art = space(width)
        elif j in (1, 5):
            art = centre(fleur(BLUE if j == 1 else RED))
        elif j == 6:
            art = centre(menu())
        else:
            art = mod(titles[j])
        x = add(ident, 1, x, y, 'cream' if j == 3 else 'grey', art, titles[j],
                width, section=section, shape='space' if j == 3 else 'standard')
    assert x == 15

# Numeric keypad. Compass arrows are printed red, the five navigation names are blue.
operators = [mod('Verr/Num'), box(12, 50, 28, 4.6, INK)+circle(26, 42, 3.7, INK)+circle(26, 63, 3.7, INK),
             l('M12 42L32 62M12 62L32 42', INK, 5), box(12, 50, 29, 4.5, INK)]
for j, code in enumerate(pad):
    add(code, 4, pad_x+j, n, 'grey', operators[j], ('Verr Num', '÷', '×', '−')[j], section='pad')


def pad_art(ch):
    out = circle(16, 41, 4.8, INK) if ch == '.' else type_path(ch, 10, 10, 33, limit=32)
    names = {'7': 'Début', '9': 'PgUp', '1': 'Fin', '3': 'PgDn', '0': 'Ins', '.': 'Suppr'}
    red_arrows = {'8': (73, 52, 'Up'), '4': (38, 75, 'Left'),
                  '6': (88, 75, 'Right'), '2': (73, 98, 'Down')}
    if ch in names:
        out += small(names[ch], 11, 96, BLUE, 79)
    if ch in red_arrows:
        out += dart(*red_arrows[ch], RED, .92)
    return out


for j, chars in enumerate(['789', '456', '123', '0.']):
    for i, ch in enumerate(chars):
        add('Numpad'+('Decimal' if ch == '.' else ch), max(1, 3-j), pad_x+(2 if ch == '.' else i),
            n+1+j, 'cream', pad_art(ch), ch, 2 if ch == '0' else 1, section='pad',
            shape='homing' if ch == '5' else 'standard')
add('NumpadAdd', 3, pad_x+3, n+1, 'grey', l('M11 131H57M34 108V154', INK, 5), '+', 1, 2, 'pad')
add('NumpadEnter', 1, pad_x+3, n+3, 'grey', mod('PadEnter'), 'Entrée / Enter', 1, 2, 'pad')

# ISO cluster, small right Shift, extra B and 0, stepped Caps and the split space pair.
punctuation('Backslash', '|', '\\', 4, 14, extra, alternate='PipeR4')
add('ShortBack', 3, 12, extra+1, 'grey', dart(9, 55, 'Left', INK, 1.12), '←', 1.5, section='compat')
add('ISOEnter', 3, 13.5, extra+1, 'grey', mod('ISO'), 'Entrée / Enter', 1.5, 2, 'compat', 'iso')
punctuation('Backslash', '|', '\\', 2, 12.5, extra+2, alternate='PipeR2')
add('CapsStepped', 2, 0, extra+2, 'grey', mod('Stepped'), 'Verr. / Niv.2', 1.75, 1, 'compat', 'stepped')
for x, w in [(0, 2), (13.25, 1.75)]:
    add('Shift'+str(int(w*100)), 1, x, extra+3, 'grey', mod('Shift'), 'Niveau 2 / Shift', w, section='compat')
character('B', 2, extra+3, 1, 'BExtra', 'compat')
add('ZeroExtra', 1, 3, extra+3, 'cream', pad_art('0'), '0 / Ins', section='compat')
add('Split225', 1, 4, extra+5, 'cream', space('red'), 'Espace fine insécable', 2.25, 1, 'space', 'space')
add('Split275', 1, 6.25, extra+5, 'cream', space('blue'), 'Espace insécable', 2.75, 1, 'space', 'space')

for code, row, x in [('Delete', 4, 0), ('PageDown', 4, 1), ('PageUp', 3, 0), ('PageDown', 2, 0),
                     ('PageUp', 2, 1), ('End', 1, 0), ('PageDown', 1, 1)]:
    word = nav_text[code]
    add(code+f'R{row}', row, nav_x+x, extra+4-row, 'grey', mod(word), word, section='compat')
add('GreyEnter', 2, nav_x+3, extra+2, 'grey', mod('Enter'), 'Entrée / Enter', 2.25, section='compat')
for i, (code, label) in enumerate([('Alt1', 'Alt'), ('Ctrl1', 'Ctrl'), ('Menu1', 'Menu')]):
    add(code, 1, nav_x+i, extra+4, 'grey', centre(menu()) if i == 2 else mod(label), label, section='compat')

# Repeated emblems on different rows or in paired widths are distinct physical caps.
for code, row, x, base, body, label in [
    ('FleurBlue', 4, 2, 'grey', fleur(BLUE), 'Fleur de lys bleu'),
    ('FleurRed', 4, 3, 'grey', fleur(RED), 'Fleur de lys rouge'),
    ('CherriesNavy', 4, 4, 'navy', cherries(True), 'Cerises / bleu'),
    ('CherriesRed', 4, 5, 'rouge', cherries(True), 'Cerises / rouge'),
    ('Smile', 4, 6, 'navy', smiling_key(), 'XXKEYCAPS'),
    ('FBB', 4, 7, 'grey', brand(), 'FBB'),
    ('Cherries', 3, 1, 'grey', cherries(), 'Cerises'),
    ('FleurRedR3', 3, 2, 'grey', fleur(RED), 'Fleur de lys rouge'),
    ('Eiffel', 2, 2, 'grey', tower(), 'Tour Eiffel'),
    ('Wine', 1, 2, 'grey', wine(), 'Vin rouge')]:
    add(code, row, nav_x+x, extra+4-row, base, centre(body), label, section='novel')
for y, w in [(3, 1.25), (4, 1.5)]:
    for j, side in enumerate(['Left', 'Right']):
        add(f'Penguin{int(w*100)}'+side, 1, nav_x+3+w*j, extra+y, 'grey', centre(penguin()),
            'Manchot', w, section='novel')

assert Counter(k['section'] for k in kit.keys) == dict(base=87, pad=17, compat=27, space=2, novel=14)
assert len(kit.ids) == len({s.lower() for s in kit.ids}) == 147 and all(k['art'] for k in kit.keys)
kit.finish()

board = json.loads((root.parents[1]/'keyboards/QK100MK2/3d/studio/layout.json').read_text('utf-8-sig'))['keys']
keys = {k['id']: k for k in kit.keys}
mapping = {b['code']: b['code'] for b in board}
mapping.update(Fn='Menu1', Delete='DeleteR4', PageUp='PageUpR3', PageDown='PageDownR2')
assert len(set(mapping.values())) == len(mapping) == len(board) == 100
row_changes = []
for b in board:
    k = keys[mapping[b['code']]]
    assert (k['w'], k['h']) == (b['u'], b['v']), b['code']
    if k['row'] != [4, 4, 3, 2, 1, 1][b['row']]:
        row_changes.append(b['code'])
assert row_changes == ['End'], row_changes
presentation = dict(initial='all', finish='原厂高度拟合 · PBT 热升华',
                    mounted=dict(Escape='CherriesRed', PrintScreen='FleurBlue',
                                 ScrollLock='FleurRed', Pause='CherriesNavy'),
                    scopeLabels=dict(mounted='樱桃与百合', novel='法语主题键'),
                    closeup=['KeyQ', 'KeyW', 'KeyE', 'KeyR', 'KeyA', 'KeyS', 'KeyD', 'KeyF',
                             'KeyZ', 'KeyX', 'KeyC', 'KeyV'])
for name, data in [('qk100-map', mapping), ('presentation', presentation)]:
    (root/(name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', 'utf8')
