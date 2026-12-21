"""Vector outlines shared with the Monster Lab modifier set."""
from press import glyph,g,p,l,circle,box

def text(s, x, y, h, c, limit=400, weight=2.1):
    d, w, z = glyph(s,'Arial',False)
    sy = h/z
    sx = min(sy,limit/w)
    brush = f'<path d="{d}" fill-rule="evenodd" fill="{c}" stroke="{c}" stroke-linejoin="round" stroke-width="{weight}"/>'
    return g(brush,f'translate({x} {y}) scale({sx:.6f} {sy:.6f})')


def dart(x,y,angle,c,scale=1):
    return g(p('M0 0L21 -9L16 -2H45V2H16L21 9Z',c),
             f'translate({x} {y}) rotate({angle}) scale({scale})')


def ret(x,y,c,scale=1):
    return g(p('M0 0L19 -8L15 -2H64V-17H68V2H15L19 8Z',c),
             f'translate({x} {y}) scale({scale})')


def symbol(word, c):
    # Icons measured within the upper 1/3 of the crown of the key.
    data = {
        'Caps':lambda:p('M12 25H37V47H12Z M22 36a3.2 3.2 0 1 1 5 0v6h-5Z',c)
                     +l('M17 21V18A7.5 7.5 0 0 1 32 18V21',c,4),
        'Tab':lambda:dart(60,18,180,c,.91)+dart(13,36,0,c,.91)+l('M63 10V26M10 28V44',c,3.5),
        'Shift':lambda:p('M23 11L13 31L21 27Q22 43 37 45L37 40Q26 38 26 27L34 31Z',c),
        'Backspace':lambda:dart(13,28,0,c),
        'Ctrl':lambda:p('M12 12H33V19L26 17L22 28L32 24L33 27V40H12Z M23 34L29 27H24Z',c)
                     +l('M31 17L43 34M37 33L43 34L44 28',c,3.8),
        'Win':lambda:p('M12 11H24V23H12Z M12 28H24V40H12Z M26 23H35V11H40V40H35V28H26Z',c),
        'Alt':lambda:p('M12 12H42V38H12Z M28 16H39V34H28Z M33 20H40V31H33Z',c),
        'Fn':lambda:l('M13 16H39M13 25H39M13 34H39',c,4),
        'Print':lambda:l('M11 19V12H45V19',c,3.3)+p('M21 23H35L28 36Z',c),
        'Scroll':lambda:p('M11 11H23L20 14L28 22L36 14L33 11H45V23L41 19L28 29L15 19L11 23Z'
                          ' M11 42V30L15 34L28 24L41 34L45 30V42H33L36 39L28 31L20 39L23 42Z',c),
        'Pause':lambda:l('M15 11V38M30 11V38',c,4.8),
        'Ins':lambda:l('M12 25V36H43V25',c,3.5)+dart(27.5,30,-90,c,.56),
        'Home':lambda:dart(14,11,45,c,.85),
        'End':lambda:dart(41,38,-135,c,.85),
        'PgUp':lambda:dart(25,10,90,c,.76)+l('M17 27H33M17 33H33',c,3.5),
        'PgDn':lambda:dart(25,43,-90,c,.76)+l('M17 26H33M17 20H33',c,3.5),
        'Del':lambda:p('M12 25L20 15H40V35H20Z M20 25L25 20H33V30H25Z',c)
                     +''.join(circle(x,y,2.2,c) for x,y in ((48,17),(48,25),(48,33),(56,17),(56,25),(56,33),(64,25))),
    }
    return data[word]()


def modifier(code, c, compact=False):
    def render(W,H):
        icon, label = {
            'CapsLock':('Caps','Caps Lock'), 'Tab':('Tab','Tabulator'),
            'Backspace':('Backspace','BackSpace'), 'Back':('Backspace','Back'),
        }.get(code, (code,code))
        if code=='Enter':
            return ret(13,62,c)+text('Enter',94,44,20,c)
        if code=='ISO':
            return ret(11,57,c,.85)+text('Enter',77,40,19,c,89)
        if code=='PadEnter':
            return text('Enter',11,108,19,c,79)+ret(16,159,c)
        if code=='BackInline':
            return dart(12,58,0,c,.86)+text('Back',64,46,21,c,102)
        if code=='ShiftIcon':
            return g(symbol('Shift',c),'translate(20 30)')
        if code in ('Esc','Num') or code.startswith('F') and code!='Fn':
            return text(code,12,48,20,c,79)
        # Keep the capital height constant even on labels with descenders.
        height=26 if any(ch in label for ch in 'gpqy') else 21
        return g(symbol(icon,c),"translate(3 2)")+text(label,15,70,height,c,min(W-18,126 if compact else W),2.55)
    return render


def dual(s,c):
    if s=='~•':return text('~',13,17,11,c,33,1)+circle(20,77,7,c)
    if s=='_-':return box(12,31,30,4.8,c)+box(12,82,19,4.6,c)
    if s=='+=':return l('M12 30H36M24 18V42M12 78H35M12 88H35',c,4.5)
    if s=='^6':return l('M12 33L24 18L36 33',c,4)+text('6',12,68,25,c,31,1.75)
    if s=='*8':return l('M23 16V39 M12 22L34 33 M12 33L34 22',c,3.6)+text('8',12,68,25,c,31,1.75)
    if s==':;':return circle(18,19,3.9,c)+circle(18,33,3.9,c)+circle(18,76,3.9,c)+text(',',14,88,14,c,8)
    if s=='"\'':return l('M14 13V25M27 13V25M20 87V99',c,4.8)
    if s=='|\\':return l('M16 13V25M16 39V51M14 67L34 97',c,4.6)
    if s[0] in '<>':
        return text(s[0],12,12,28,c,32)+ (circle(18,91,4,c) if s[1]=='.' else text(',',14,86,14,c,9))
    if s[0] in '{}?':return text(s[0],12,11,37,c,26)+text(s[1],12,62,35,c,26)
    return text(s[0],12,15,26,c,31,1.75)+text(s[1],12,68,25,c,31,1.75)


def arrows_ink(direction,c):
    x,y,angle={'Left':(10,30,0),'Right':(56,30,180),'Up':(31,10,90),'Down':(31,52,-90)}[direction]
    return dart(x,y,angle,c,.98)
