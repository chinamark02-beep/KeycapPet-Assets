"""Rebuild the FBB Red Alert kit, traced SVGs, display options and QK100 map."""
from collections import Counter
import json
from pathlib import Path

from press import Kit, arrows, box, circle, letters, nav, pad, pairs, tsangan
import red_ink as ink
import novelties as art

ROOT = Path(__file__).resolve().parent
PALETTE = dict(ivory='#e5dfd0', grey='#a5a39a', alert='#ac2426')
kit = Kit(ROOT, 'fbb-red-alert', 'FBB 红警', PALETTE,
          'FBB RED ALERT · 红警 · Design by FBB · © XXKEYCAPS. Based on the supplied layout sheet.')
kit.doc.update(sources={'sheet': 'FBB红警.png'}, profile='Cherry', process='PBT · 热升华（外观拟合）')


def add(code, row, x, y, color, draw, label, w=1, h=1, shape='standard', sec='base'):
    end = kit.add(code, row, x, y, color, draw, w, h, shape, sec, label)
    kit.keys[-1].update(finish='PBT dye-sublimation', source='sheet', profile='Cherry R' + str(5 - row))
    return end


# Positions are in key units. The vendor names both top rows R4.
X_NAV, X_PAD, OFFSET, EXTRA = 15.35, 18.7, .35, 7.25
add('Escape', 4, 0, 0, 'grey', ink.label('Esc'), 'Esc')
for i in range(12):
    key = 'F' + str(i + 1)
    add(key, 4, 2 + i + (i // 4) * .5, 0, 'grey' if 4 <= i < 8 else 'ivory', ink.label(key), key)
for i, (code, text) in enumerate([('PrintScreen', 'PrtSc'), ('ScrollLock', 'Scroll'), ('Pause', 'Pause')]):
    add(code, 4, X_NAV + i, 0, 'grey', ink.label(text), text)
for i, (code, top, bottom) in enumerate(pairs):
    add(code, 4, i, OFFSET+1, 'alert', ink.digit(top, bottom), top + bottom + (' ♥' if i == 2 else ''))
add('Backspace', 4, 13, OFFSET+1, 'alert', ink.backspace(), '← Backspace / Clear', 2)

suffixes = [[('BracketLeft', '{['), ('BracketRight', '}]'), ('Backslash', '|\\')],
            [('Semicolon', ':;'), ('Quote', '"\'')], [('Comma', '<,'), ('Period', '>.'), ('Slash', '? /')]]
for i, (word, x) in enumerate(letters):
    for ch in word:
        x = add('Key'+ch, 3-i, x, OFFSET+2+i, 'ivory', ink.single(ch), ch,
                shape='homing' if ch in 'FJ' else 'standard')
    for code, label in suffixes[i]:
        x = add(code, 3-i, x, OFFSET+2+i, 'ivory', ink.punctuation(code), label, 1.5 if code == 'Backslash' else 1)
add('Tab', 3, 0, OFFSET+2, 'grey', ink.tab(), 'Tab', 1.5)
add('CapsLock', 2, 0, OFFSET+3, 'grey', ink.caps(), 'Caps Lock', 1.75)
add('Enter', 2, 12.75, OFFSET+3, 'grey', ink.enter(), 'Enter', 2.25)
add('ShiftLeft', 1, 0, OFFSET+4, 'grey', ink.shift(), 'Shift', 2.25)
add('ShiftRight', 1, 12.25, OFFSET+4, 'grey', ink.shift(), 'Shift', 2.75)

for i, code in enumerate(nav):
    add(code, 4-i//3, X_NAV+i%3, OFFSET+1+i//3, 'alert' if i < 3 else 'grey',
        ink.label(code, ink.WHITE if i < 3 else ink.RED), code)
for direction, x, y in arrows:
    add('Arrow'+direction, 1, X_NAV+x, OFFSET+4+y, 'ivory', ink.arrow(direction), direction)

mod_ids = ['ControlLeft', 'MetaLeft', 'AltLeft', 'Space', 'AltRight', 'MetaRight', 'Fn', 'ControlRight']
mod_labels = ['Control', 'Super', 'Alt', 'Space', 'Alt', 'Super', 'Func', 'Control']
for extra in (False, True):
    x = 0
    for i, w in tsangan if extra else [(i, 6.25 if i == 3 else 1.25) for i in range(8)]:
        code = mod_ids[i] + ('Tsangan' if extra else '')
        text = mod_labels[i]
        x = add(code, 1, x, EXTRA+4 if extra else OFFSET+5, 'ivory' if i == 3 else 'grey',
                None if i == 3 else ink.label(text), text, w,
                shape='space' if i == 3 else 'standard', sec='compat' if extra else 'base')
    assert x == 15

for i, (code, op, text) in enumerate(zip(pad, ink.operators(), ('Num Lock', '/', '×', '−'))):
    add(code, 4, X_PAD+i, OFFSET+1, 'alert', op, text, sec='pad')
for j, word in enumerate(('789', '456', '123', '0.')):
    for i, ch in enumerate(word):
        code = 'Numpad' + ('Decimal' if ch == '.' else ch)
        add(code, max(3-j, 1), X_PAD+(2 if ch == '.' else i), OFFSET+2+j, 'ivory',
            circle(15, 42, 4, ink.RED) if ch == '.' else ink.single(ch), ch, 2 if ch == '0' else 1,
            sec='pad', shape='homing' if ch == '5' else 'standard')
plus = box(11, 134, 23, 5, ink.RED) + box(20, 125, 5, 23, ink.RED)
add('NumpadAdd', 3, X_PAD+3, OFFSET+2, 'grey', plus, '+', h=2, sec='pad')
add('NumpadEnter', 1, X_PAD+3, OFFSET+4, 'grey', ink.enter('pad'), 'Enter', h=2, sec='pad')


def alt(code, row, x, label, draw, width=1, color='grey', *, bottom=False, shape='standard', h=1):
    add(code, row, x, EXTRA + (4 if bottom else 4-row), color, draw, label, width, h, shape, 'compat')


alt('PipeR4', 4, 14, '|\\', ink.pipe(ink.WHITE), color='alert')
alt('ShortBack', 3, 12, '← Backspace', ink.backspace(True), 1.5)
alt('ISOEnter', 3, 13.5, 'ISO Enter', ink.enter('iso'), 1.5, shape='iso', h=2)
alt('PipeR2', 2, 12.5, '|\\', ink.pipe(), color='ivory')
alt('CapsStepped', 2, 0, 'Caps Lock', ink.caps(), 1.75, shape='stepped')
alt('Shift200', 1, 0, 'Shift', ink.shift(), 2)
alt('BExtra', 1, 2, 'B', ink.single('B'), color='ivory')
alt('ZeroExtra', 1, 3, '0', ink.single('0'), color='ivory')
alt('Shift175', 1, 13.25, 'Shift', ink.shift(), 1.75)
alt('DeleteR4', 4, X_NAV, '● Delete', ink.indicator('Delete', ink.WHITE), color='alert')
alt('PageUpR3', 3, X_NAV, 'Page UP', ink.label('PageUp'))
alt('PageDownR2', 2, X_NAV, 'Page DN', ink.label('PageDown'))
alt('EndR1', 1, X_NAV, '● End', ink.indicator('End'))
for i, word in enumerate(('Alt', 'Ctrl', 'Fn')):
    alt(word+'1', 1, X_NAV+i, word, ink.label(word), bottom=True)
for i, (x, w) in enumerate(((4, 2.75), (6.75, 2.25))):
    add('Split'+str(i+1), 1, x, EXTRA+5, 'ivory', None, 'Space', w, shape='space', sec='space')


def novel(code, row, index, label, draw, w=1, color='grey', *, bottom=False):
    add(code, row, X_NAV+index, EXTRA+(4 if bottom else 4-row), color, draw, label, w, sec='novel')


novel('NovelBinRed', 4, 1, '投放 · 红', art.bin_sign(ink.WHITE), color='alert')
novel('NovelRunner', 4, 2, '奔跑', art.runner(), color='alert')
novel('NovelBinGrey', 4, 3, '投放 · 灰', art.bin_sign(ink.RED))
novel('NovelFBB', 4, 4, 'FBB', art.brand())
novel('NovelCherry', 4, 5, '樱桃', art.cherries())
novel('NovelMac', 3, 1, '电脑', art.computer())
novel('NovelKitten', 3, 2, '小猫', art.kitten())
novel('NovelTyping', 2, 1, '正在输入', art.typing())
novel('NovelGesture', 2, 2, '比心', art.gesture())
novel('NovelCherryEnter', 2, 3, 'CHERRY', art.cherry_enter(), 2.25)
novel('NovelAlien', 1, 1, '像素外星人', art.alien())
novel('NovelMail', 1, 2, '情书', art.mail())
for w in (1.25, 1.5):
    for j, side in enumerate(('Left', 'Right')):
        novel('NovelPet'+str(int(w*100))+side, 1, 3+j*w, '红白小兽', art.pet(), w, bottom=w == 1.5)

assert Counter(k['section'] for k in kit.keys) == dict(base=87, pad=17, compat=23, space=2, novel=16)
assert sum(bool(k['art']) for k in kit.keys) == 141
kit.finish()

layout = ROOT.parent.parent/'keyboards/QK100MK2/3d/studio/layout.json'
board = json.loads(layout.read_text('utf-8-sig'))['keys']
mapping = {k['code']: k['code'] for k in board}
mapping.update(Fn='Fn1', Delete='DeleteR4', PageUp='PageUpR3', PageDown='PageDownR2')
catalog = {k['id']: k for k in kit.keys}
assert len(set(mapping.values())) == len(board) == 100
for switch in board:
    code = switch['code']
    cap = catalog[mapping[code]]
    assert (cap['w'], cap['h']) == (switch['u'], switch['v']), code
    expected = (4, 4, 3, 2, 1, 1)[switch['row']]
    assert cap['row'] == (3 if code == 'End' else expected), code

preview = dict(initial='all', finish='Cherry · PBT 热升华拟合',
               mounted={'Escape': 'NovelFBB', 'Enter': 'NovelCherryEnter',
                        'PrintScreen': 'NovelBinRed', 'ScrollLock': 'NovelRunner', 'Pause': 'NovelCherry',
                        'MetaLeft': 'NovelPet125Left', 'MetaRight': 'NovelPet125Right'},
               scopeLabels={'mounted': '樱桃与红白小兽', 'novel': '红警主题键'},
               closeup=['Digit1', 'Digit2', 'Digit3', 'KeyQ', 'KeyW', 'KeyE', 'KeyA', 'KeyS', 'KeyD'])
for name, data in [('qk100-map.json', mapping), ('presentation.json', preview)]:
    (ROOT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', 'utf8')
