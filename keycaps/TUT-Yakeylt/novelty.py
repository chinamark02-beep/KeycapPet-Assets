"""The 27 bottom-row novelties on the Yakeylt sheet, including the two-row caps."""
from math import cos, pi, sin

from press import box, circle, g, glyph, l, p

RED, CREAM = '#B42B30', '#F4E3CC'
ISO_BAND = 39


def wordmark(x, y, width, ink=RED):
    # Measured against (800, 108) on the large Yakeylt heading. Use the same
    # outline on the two foil seals, the ISO Enter and the horizontal Enter.
    d = ('M18 12H52Q54 12 55 14L73 48L90 14Q91 12 93 12H127Q130 12 129 15'
         'L89.6 77V110Q89.6 112.5 87 112.5H57.5Q55 112.5 55 110V77L16 15Q15 12 18 12Z'
         'M178.6 45V40.5Q178.6 38.3 181 38.3H205Q207.3 38.3 207.3 40.5V110'
         'Q207.3 112.5 205 112.5H181Q178.6 112.5 178.6 110V105'
         'Q170 114 156 114C132 114 117.8 98.6 117.8 75.4C117.8 51 134 36.8 156 36.8'
         'Q170 36.8 178.6 45Z'
         'M151 75.4C151 58.6 176.6 58.6 176.6 75.4C176.6 92 151 92 151 75.4Z'
         'M225 9.8H253.5Q255.8 9.8 255.8 12V59.5L274 39.6Q275 38.3 277 38.3H308'
         'Q312 38.3 309.5 41L287.5 63L312.7 109.6Q314 112.5 311 112.5H280'
         'Q278 112.5 277 110.5L264 85L255.8 93V110Q255.8 112.5 253.5 112.5H225'
         'Q222.5 112.5 222.5 110V12Q222.5 9.8 225 9.8Z'
         'M349 82.2C350.7 91 364.4 92 371 86Q372 85 374 85.5L398 92.8Q400 93.5 399 95.5'
         'C391.6 108 376.6 114 359 114C333 114 315.5 98 315.5 75.4'
         'C315.5 52 333 36.8 359 36.8C386 36.8 403.1 53.3 401.7 79.4Q401.7 82.2 399 82.2Z'
         'M348.3 68.5H370.4C368 56 351 56 348.3 68.5Z'
         'M405 38.3H434Q436 38.3 437 40.4L451.7 75L466.8 40.4Q467.7 38.3 470 38.3H496'
         'Q499.4 38.3 498.3 41L453.4 140Q452.5 142.2 450.5 142.2H423Q420 142.2 421 139.6'
         'L435.5 106.7L403 41Q402 38.3 405 38.3Z'
         'M562.5 20.8H591Q593.3 20.8 593.3 23V38.8H607.5Q610 38.8 610 41V61'
         'Q610 63.5 607.5 63.5H593.3V84C593.3 89.3 597.5 91.1 601 87Q602 86 604 86.8'
         'L622 93.5Q624 94.3 623 96.8C618.3 108.3 604.6 114 590 114'
         'C569.4 114 560 103.1 560 83V63.5H551.5Q549.3 63.5 549.3 61V41'
         'Q549.3 38.8 551.5 38.8H560V23Q560 20.8 562.5 20.8Z')
    return g(p(d, ink) + box(507.8, 9.8, 33.5, 102.7, ink, 2.5),
             f'translate({x} {y}) scale({width/607.6:.6f}) translate(-319.6 -76)')


def kana(x, y, width):
    # Coordinate origin (800, 269) on the sheet. The left and right crescents
    # meet the baseline of the logo at the same angle.
    crescent = p('M153 15.5C74 29.5 15.3 54.8 15.3 86C15.3 117.4 74 142.6 153 156.5'
                 'Q156.5 157 154.5 153C106 135.2 78.2 112.4 78.2 86'
                 'C78.2 59.6 106 36.8 154.5 19Q156.5 15.2 153 15.5Z', RED)
    letters = p('M162 44L180.4 41.6L182.8 61L225 55.5Q227.6 55 227.3 58'
                'Q226.4 91.2 203.5 107.5L190 95.6Q201.2 88.6 206 74.6L184.5 77.5'
                'L190 128.5L171 130.4L165.4 80.6L145.6 83.3L143.7 66L163.5 63.4Z'
                'M268.6 42.6L286.3 41.6L287.5 56.9L317.4 55.3L318.5 72.6L288.6 74.1'
                'L289.6 86.8L321.2 85.1L322.3 102.2L290.7 103.8L292.5 129.4L274.4 130.8'
                'L272.6 105L241 106.9L240 89.5L271.6 87.8L270.6 75.1L241.8 76.7'
                'L240.8 59.4L269.6 57.9Z'
                'M344.6 50H362.6C363 85 363.7 108 340.4 127.9L325.5 115.6'
                'C344.4 102 345.6 87 344.6 50Z'
                'M371 48.7H389.4L388.4 101.6Q398.7 94.7 404.7 79.3L417.5 91.3'
                'Q404 123.4 370.7 126Z'
                'M433.5 44.3H453.1V71Q475.5 74.3 497.5 84.7L488.7 102.6'
                'Q468.8 93.1 453.1 89.9V128.9H433.5Z', RED)
    return g(crescent + letters + g(crescent, 'translate(638.7 0) scale(-1 1)'),
             f'translate({x} {y}) scale({width/608:.6f}) translate(-319.35 -86)')


def smile():
    return (circle(23.5, 56.5, 5.25, RED) + circle(76.5, 56.5, 5.25, RED)
            + l('M35.4 62.4C42.5 70.7 57.5 70.7 64.6 62.4', RED, 3.1))


def bottle():
    body = l('M35.5 25L27.8 39.5Q27.2 40.8 27.2 43V52C27.2 54 31.6 57 31.6 61'
             'V65Q31.6 68.5 27.5 70.5V92Q27.5 93 29 93H71Q72.5 93 72.5 92V70.5'
             'Q68.4 68.5 68.4 65V61C68.4 57 72.8 54 72.8 52V43Q72.8 40.8 72.2 39.5'
             'L64.5 25Z', RED, 1.8)
    return (body + box(34, 20.2, 32, 8.2, RED, 1.2)
            + box(37.3, 42, 25.4, 6, RED, 1)
            + p('M35 79C35 73.5 65 73.5 65 79C65 84.5 35 84.5 35 79Z', RED))


def foil(red_key):
    # Radial crimping around the edge. Only the cream key has an unprinted
    # strip running through the two halves.
    rim = []
    for i in range(72):
        a = i*pi/36
        r = 37 if i % 2 == 0 else 32.6
        rim.append((r*cos(a), r*sin(a)))
    if red_key:
        outline = rim
    else:
        upper = [(x, y) for x, y in rim if y < -12.5]
        outline = upper + [(-x, -y) for x, y in upper]
    def polygon(points, color):
        return p('M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in points) + 'Z', color)
    if red_key:
        icon = polygon(outline, CREAM)
    else:
        mid = len(outline)//2
        icon = polygon(outline[:mid], RED) + polygon(outline[mid:], RED)
    return g(icon + wordmark(0, 0, 61), 'translate(50 57.5) rotate(-45)')


def lettering(s, x, y, w, h, font='Yu Gothic Medium', bold=False):
    d, width, height = glyph(s, font, bold)
    return g(p(d, RED), f'translate({x-w/2:.3f} {y-h/2:.3f}) scale({w/width:.6f} {h/height:.6f})')


def volume(s, x, y, width):
    return lettering(s, x, y, width, 15.6, 'Segoe UI', True)


def iso(w, h, band):
    # Artwork positions follow the close-up. The lower printing is centred
    # on the 1.25u stem and clears the cutout at the left edge.
    return (box(0, 0, w, ISO_BAND, band)
            + wordmark(w/2, 81, 141)
            + l('M135.5 122.5V136.2H85', RED, 3.1)
            + p('M66.2 137.4Q64.3 136.2 66.2 135L88 125.7Q91 124.8 90.6 127.8'
                'L87 136.2L90.6 144.6Q91 147.6 88 146.7Z', RED)
            + kana(106.7, 190, 114)
            + volume('275ml', 126.9, h-30.5, 62))


def nutrition(w, h):
    out = lettering('栄養成分(100ml当たり)', w/2, 47.5, 208, 17.2, 'Yu Gothic', True)
    out += l('M22 69H229Q232 69 232 72V250Q232 253 229 253H22Q19 253 19 250'
             'V72Q19 69 22 69Z M19 115H232M19 161H232M19 207H232', RED, 1.8)
    for i, (s, width, number, number_width) in enumerate([
        ('熱量 (kcal)', 89, '12', 19),
        ('たんぱく質(g)', 108, '2.5', 28),
        ('脂質(g)', 59, '0.1', 25),
        ('PBT(%)', 68, '>90', 33)
    ]):
        y = 92 + i*46
        out += lettering(s, 33+width/2, y, width, 17)
        out += lettering(number, 215-number_width/2, y, number_width, 13.5, 'Arial')
    return out


def add_novelties(kit):
    start = len(kit.keys)

    def add(code, line, x, body, label, w=1, h=1, color='cream', shape='standard'):
        row = max(1, 4-line)
        end = kit.add(code, row, x, 16.75+line, color, body, w, h,
                      shape=shape, sec='novel', label=label)
        kit.keys[-1].update(source='sheet', profile=f'Cherry R{5-row}', finish='PBT dye-sublimation')
        return end

    for line in range(4):
        add(f'SmileR{4-line}', line, 0, smile(), '笑脸')
    add('KanaTilt', 0, 1, g(kana(0, 0, 103), 'translate(50 57.5) rotate(-45)'), 'ヤキルト · 斜排')
    for j in range(4):
        add(f'Bottle{j+1}', 0, 2+j, bottle(), f'乳酸菌瓶 {j+1}')
    add('SealRed', 0, 6, foil(True), 'Yakeylt · 奶油色封盖', color='red')
    add('SealCream', 0, 7, foil(False), 'Yakeylt · 红色封盖')
    add('YakeyltEnter', 2, 1, lambda w, h: wordmark(w/2, h/2, 216), 'Yakeylt', 2.25)
    add('KanaEnter', 2, 3.25, lambda w, h: kana(w/2, h/2, 239), 'ヤキルト', 2.25)
    # The kit bounds include the empty notch in the ISO key's bounding box.
    add('YakeyltISO', 1, 5.5, lambda w, h: iso(w, h, kit.doc['palette']['red']),
        'Yakeylt / ヤキルト / 275ml', 1.5, 2, shape='iso')
    add('Nutrition', 1, 7, nutrition, '栄養成分(100ml当たり)', 2, 2)

    for line, x, wide, narrow in [(3, 1, 1.25, 1.25), (4, 0, 1.5, 1)]:
        for stem, label, width, text_width in [
            ('Culture', '乳酸菌', wide, 68), ('Fridge', 'れいぞう', wide, 84),
            ('Volume', '125ml' if line == 3 else '100ml', narrow, 62)
        ]:
            def draw(w, h):
                if stem == 'Volume':
                    return volume(label, w/2, h/2, text_width)
                return lettering(label, w/2, h/2, text_width, 20)
            for side in ('Left', 'Right'):
                x = add(stem + str(int(100*width)) + side, line, x, draw, label, width)
    assert len(kit.keys)-start == 27
