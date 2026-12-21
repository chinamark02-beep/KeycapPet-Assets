"""FBB French. Separate the screen colours from the colour of each key."""
from press import box, circle, g, l, p

INK = '#15131a'
RED = '#971e2c'
BLUE = '#0b376d'
IVORY = '#fff9e9'


def centre(symbol, y=53, scale=1):
    def draw(W, H):
        return g(symbol, f'translate({W / 2:.3f} {y}) scale({scale}) translate(-50 -50)')
    return draw


def fleur(c):
    # Both scrolls flare out from the knot. The middle petal tapers into the same stem.
    left = p('M48 61C46 46 37 35 29 35C12 33 12 55 31 60'
             'C23 52 27 43 34 46C39 47 42 53 43 61Z', c)
    middle = p('M50 15C33 35 46 42 49 61H51C54 42 67 35 50 15Z'
               'M45 66Q45 73 38 76Q44 77 47 75L50 84L53 75Q56 77 62 76'
               'Q55 73 55 66Z', c)
    return middle + left + g(left, 'translate(100 0) scale(-1 1)') + box(40, 61, 20, 4, c, 1)


def cherries(monochrome=False):
    fruit, stem = (IVORY, IVORY) if monochrome else (RED, BLUE)
    # Keep unprinted counters for the leaf vein, light on the fruit and the two stalks.
    leaf = p('M35 22C48 13 70 11 84 33Q64 43 42 27C55 28 63 32 73 31'
             'Q55 23 35 22Z', stem)
    stalks = l('M33 54Q34 34 35 19C45 25 61 31 67 54', stem, 3.3)
    left = p('M30 48C20 44 13 53 13 63C13 77 22 82 32 82Q45 82 49 72'
             'Q43 59 49 52C45 47 40 46 36 48L34 53Q29 55 30 48Z'
             'M24 52Q16 57 20 68L23 67Q20 60 26 55Z', fruit)
    right = p('M63 47C53 43 47 52 48 63C49 75 57 81 67 81'
              'C84 81 90 60 82 51Q76 44 69 47L70 53L65 53Z'
              'M58 51Q50 56 55 68L58 66Q55 58 61 54Z', fruit)
    return leaf + stalks + left + right


def smiling_key():
    body = p('M12 52L24 13Q46 19 67 9L90 25L77 87H16Z'
             'M19 50L28 19Q44 23 62 16L53 47Q39 53 19 50Z', IVORY)
    face = (l('M34 27L33 30M48 26L47 29', IVORY, 4.2)
            + l('M29 37Q38 44 49 36', IVORY, 3.2))
    return body + face


def brand():
    # Italic stencil with a compressed centre B, following the mark on the R4 key.
    letter = p('M0 0H14C29 0 29 13 22 17C31 20 27 36 14 36H0Z'
               'M9 7V14H13C19 14 19 7 14 7Z'
               'M9 21V29H14C20 29 20 21 14 21Z', INK)
    return g(p('M0 0H24V8H9V15H22V22H9V36H0Z', INK)
             + g(letter, 'translate(26 0)') + g(letter, 'translate(55 0)'),
             'translate(12 32) skewX(-12)')


def tower():
    outline = p('M47 13H53C53 43 60 71 78 100H66C60 82 40 82 34 100H22'
                'Q46 61 47 13Z M50 52L44 72H56Z', BLUE)
    return outline + l('M50 7V14', BLUE, 2.6) + box(39.5, 56, 21, 3.4, BLUE) + box(32, 73, 36, 4, BLUE)


def wine():
    bottle = p('M57 28H69V32C69 42 78 40 78 55V91Q78 95 74 95H52Q48 95 48 91'
               'V55C48 40 57 42 57 32Z M51.4 55V79H74.6V55Z', RED)
    glass = (l('M21 49H40Q46 73 31 73Q15 73 21 49Z M31 73V94 M24 94H38', RED, 3.4)
             + p('M20 63H41Q31 84 20 63Z', RED))
    return box(58, 8, 10, 15, RED, 1.8) + glass + bottle


def penguin():
    # The four outlined penguin novelties have no solid belly or background fill.
    outline = l('M22 68C21 48 34 45 35 35C35 27 32 9 49 9C66 9 65 24 66 33'
                'C66 43 84 50 79 69 M29 55Q22 68 40 77L39 81Q43 85 50 85'
                'Q59 85 62 80L64 75Q77 72 73 55 M37 87Q51 91 64 87', INK, 2.7)
    belly = l('M42 39C42 45 28 59 35 70M57 39C58 47 72 57 66 70', INK, 2.1)
    foot = l('M34 73Q26 60 20 68Q20 73 14 74Q13 80 17 85L32 89'
             'Q44 92 40 81Q39 77 34 73Z', INK, 2.8)
    face = (l('M38 34Q47 26 57 33Q60 36 56 38L49 41Q42 41 38 34Z'
              'M39 35Q48 37 57 34M40 31Q40 20 47 26V29M49 29Q51 19 57 26V32', INK, 2)
            + circle(45, 29, 1.7, INK) + circle(53, 29, 1.9, INK))
    return outline + belly + foot + g(foot, 'translate(100 0) scale(-1 1)') + face


def menu():
    pane = box(25, 26, 46, 5, INK) + l('M26 36H70V73H26Z M27 41H68M32 49H53'
                                     'M32 57H51M32 65H60', INK, 3.1)
    cursor = p('M57 44L79 59L72 60L80 68L76 71L68 63L64 70Z'
               'M61 50L65 63L67 58L73 57Z', INK)
    return pane + cursor
