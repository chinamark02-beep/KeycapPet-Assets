"""Drawings on the supplementary tray. All strokes and fills are transparent around the ink."""
from press import g, p, l, circle, box
from red_ink import RED, WHITE, outline, heart

GREEN = '#155f39'
LEAF = '#35814d'
DARK = '#800b15'


def bin_sign(c):
    # The four tiny blocks above the basket are only ~5 pixels high each.
    # Follow visible strokes without expanding the wording.
    blocks = ('11111011011', '00110011111', '01111001110', '10101011111', '00100011001',
              '01010001100', '11111011111', '10111011101', '11011011111', '11111010111')
    inscription = pixels(blocks, 10, 7, 3.12, c)
    person = (circle(71, 21, 7, c)
              + p('M61 31Q65 29 71 29H78Q87 29 87 37V62Q87 67 82 65V40H80V95'
                  'Q80 101 73 98L72 62H69L68 97Q62 101 61 95V41L54 50L39 56'
                  'Q34 57 36 51L49 45Z', c))
    basket = (l('M17 63L22 97H43L48 63', c, 3.6)
              + p('M25 61L34 59L38 71L36 79L31 76Z', c)
              + box(31, 82, 4.5, 4.5, c, 1) + circle(29, 91, 2.6, c))
    return inscription + person + basket


def runner():
    # Silhouette and the narrow trailing line are separate marks.
    person = (circle(25, 22, 10, WHITE) +
              p('M25 29L32 25H59Q64 25 67 29L76 39L83 31Q92 31 89 40L81 51'
                'L69 59L79 47Q84 43 88 48L73 65L60 66L60 72H78Q84 77 78 82'
                'H52Q49 82 49 78V66L40 76V96Q35 101 30 96V71L41 60L32 53V57'
                'Q32 61 28 61H12Q7 55 12 51H24Z '
                'M54 36L65 47L70 44L61 36Z', WHITE))
    return g(person + l('M86 49L85 59L86 70', WHITE, 2.1), 'translate(1 1) scale(.98 .96)')


def brand():
    return g(outline('FBB', 0, 0, 80, 37, RED, 'Arial Black', False),
             'translate(14 39) skewX(-11)')


def cherries():
    branch = l('M25 45Q33 15 41 22Q61 26 71 44M41 22Q40 45 39 65', GREEN, 4.2)
    fruit = ''
    for x, y in [(24, 52), (71, 53), (39, 74)]:
        fruit += g(p('M0 -11C-10 -18 -17 -10 -16 -1C-14 11 -7 15 0 15'
                     'C9 15 16 6 15 -4C14 -12 8 -15 0 -11Z', DARK)
                   + p('M0 -10C-9 -16 -16 -8 -13 1Q-9 10 0 10Q13 9 12 -2Q11 -14 0 -10Z', RED)
                   + p('M-11 -4Q-8 -11 -3 -9Q-4 -5 -11 -4Z', '#cc3941'),
                   f'translate({x} {y})')
    leaves = (p('M39 20Q66 17 67 43Q42 43 39 20Z M43 32Q70 39 56 81Q37 63 43 32Z', GREEN)
              + p('M42 22Q63 23 64 39Z M45 37Q63 50 55 75Z', LEAF)
              + l('M38 16L43 25L55 72M43 25L63 40', GREEN, 2.2))
    return branch + fruit + leaves


def cherry_enter():
    return (outline('CHERRY', 12, 43, 184, 32, RED, 'Times New Roman')
            + g(cherries(), 'translate(200 6) scale(.89 .90)'))


def computer():
    # Monitor, lower drive, keyboard and the wire at the right of the case.
    return (l('M32 21H66Q74 21 74 27L75 67H25V27Q25 21 32 21Z'
              'M25 65L19 75H70L75 67M19 76L15 84H66L70 76M51 59H65'
              'M74 52C83 48 84 71 73 69M22 71H70', RED, 3)
            + box(31, 27, 36, 24, RED, 4)
            + box(29, 57, 4, 4, RED, 1)
            + ''.join(box(x, 78, 3.5, 3, RED) for x in range(21, 64, 6)))


def kitten():
    return (l('M28 33L35 19L46 27Q52 25 59 27L70 19L76 35'
              'Q89 51 71 58Q51 64 31 58Q14 52 28 33Z'
              'M34 60L27 73Q24 82 36 82H66Q76 80 70 71L65 60'
              'M70 76Q84 79 78 70M41 79V74M57 79V74', RED, 3.5)
            + circle(39, 44, 2.6, RED) + circle(62, 44, 2.6, RED)
            + l('M46 49Q49 54 51 49Q54 54 56 49', RED, 2.4)
            + p('M31 59Q50 66 68 59L66 68H48L40 80H27Z', RED)
            + g(heart(RED), 'translate(54 68) scale(.47)'))


def typing():
    return (outline('正在', 17, 21, 66, 30, RED, 'Microsoft YaHei')
            + outline('输入', 17, 57, 66, 30, RED, 'Microsoft YaHei'))


def gesture():
    fingers = l('M40 89Q31 78 33 69Q34 62 40 60L45 51Q48 47 51 54L53 61'
                'M51 53L58 48Q66 45 65 52L59 60M57 56Q67 55 66 62L62 65'
                'M60 64Q69 66 67 72Q69 80 58 88M40 60L44 65M47 71L48 63L56 57',
                RED, 3.1)
    return fingers + g(heart(RED), 'translate(54 31) scale(.95 .83)')


def pixels(rows, x0, y0, pitch, color):
    cells = ''.join(f'M{x} {y}h1v1h-1Z' for y, row in enumerate(rows)
                    for x, bit in enumerate(row) if bit == '1')
    return g(p(cells, color), f'translate({x0} {y0}) scale({pitch})')


def alien():
    rows = ('001000000100', '000100001000', '000111111000', '001111111100',
            '011001100110', '011001100110', '111111111111', '101111111101',
            '100111111001', '000100001000', '001100001100')
    return pixels(rows, 10, 15, 6.65, RED)


def mail():
    return (l('M23 36H77V70H23ZM24 37L50 57L76 37', RED, 3.3)
            + g(heart(RED), 'translate(50 55) scale(.91 .71)'))


def pet():
    # Shared artwork. The wider cap has a larger clear margin at either side.
    tail = (p('M29 61C17 60 9 76 16 82C23 91 31 72 37 72L35 58Z'
              'M75 54C81 64 95 63 94 74C94 90 77 85 73 73Z', RED)
            + p('M82 68Q92 71 88 77Q87 71 82 68Z M17 78Q16 71 24 68L19 78Z', WHITE))
    body = (p('M37 40Q24 46 27 63L25 78L34 86Q43 100 51 83L65 82Q79 93 78 75'
              'L77 57Q77 46 69 43Z', DARK)
            + p('M33 49Q28 50 30 74Q33 84 40 85L47 78L41 52Z', RED)
            + p('M40 48Q56 52 70 46L75 73Q77 85 70 80L65 76L48 78Q44 91 39 84'
                'L38 72Q34 61 40 48Z', WHITE)
            + l('M37 66L40 75M73 64L72 74', RED, 2.8))
    face = (p('M33 44L38 19L39 6Q44 2 55 11Q61 8 65 10L72 4Q79 2 81 18'
              'Q92 29 79 44Q73 56 49 54Q32 53 33 44Z', DARK)
            + p('M38 42L41 20L43 10L54 16L67 14L76 8L78 20Q87 31 75 42'
                'Q61 53 38 42Z', RED)
            + p('M40 43Q39 37 45 34L50 22Q55 15 60 21L66 27Q67 17 74 16'
                'Q80 19 80 26L74 32Q68 34 72 41Q63 52 40 43Z', WHITE)
            + p('M44 18L44 12L51 17Z M72 14L76 9L76 14Z', '#e48071')
            + circle(56, 26, 2.3, DARK) + circle(75, 23, 2.1, DARK)
            + p('M65 30Q70 27 74 30Q72 36 68 35Z', DARK)
            + l('M69 34Q66 41 60 37M69 34Q71 39 76 35', DARK, 2.3))
    design = tail + body + face
    return lambda width, height: g(design, f'translate({width/2-51:.2f} 6) scale(.96 .95)')
