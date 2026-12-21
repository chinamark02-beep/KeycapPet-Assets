"""HX-20 R2 NOV top mould graphics & front pad prints, hand traced from cards 2–4 and photos 1/7.

top(name, ink) and front(name, ink) return a transparent 1000x1000 SVG fragment.
Stretch the enclosing viewBox onto the corresponding surface, without letterboxing.
Small lettering is redrawn from strokes. There are no external fonts or images.
"""
UNITS = {'power':1,'cass':1,'rc':1,'rl':1,'rec':1,'hx':1,
         'back':2,'tab':1.5,'printer':1.75,'glove':2.25,'speaker':2.25,
         'computer':2.25,'push':1.25,'drive':1.25,'tape':1,'rec125':1.25,
         'tape15':1.5,'rec15':1.5}
AR = {1:1.,1.25:1.39,1.5:1.76,1.75:2.13,2:2.5,2.25:2.9}

def _path(d):
    return f'<path fill-rule="evenodd" d="{d}"/>'

def _line(d,thick=1,rounded=True):
    cap = 'round' if rounded else 'butt'
    join = 'round' if rounded else 'miter'
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{thick}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>'

def _circle(x,y,r):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}"/>'

def _box(x,y,w,h,r=0):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}"/>'

def _xf(content,x,y,xs=1,ys=1):
    return f'<g transform="translate({x:g} {y:g}) scale({xs:g} {ys:g})">{content}</g>'

def _ink(content,ink,sx):
    return f'<g fill="{ink}" color="{ink}" transform="scale({sx:.9f} 1)">{content}</g>'.replace('currentColor',ink)

# The Japanese front legends and industrial Latin strokes use separate proportions.
_TYPE = {
'A':'M0 100L35 0L70 100M12 68H58',
'B':'M0 0H40C77 0 77 47 40 47H0V0M0 47H41C81 47 81 100 41 100H0Z',
'C':'M68 20C52 -11 0 -10 0 50S52 111 68 79',
'D':'M0 0H26Q70 0 70 50T26 100H0Z',
'E':'M68 0H0V100H68M0 48H59',
'F':'M68 0H0V100M0 48H59',
'G':'M68 19C54 -12 0 -9 0 50C0 99 37 112 70 90V54H39',
'H':'M0 0V100M70 0V100M0 48H70',
'I':'M0 0V100',
'K':'M0 0V100M0 61L65 0M27 35L70 100',
'L':'M0 0V100H68',
'M':'M0 100V0L40 98L80 0V100',
'N':'M0 100V0L70 100V0',
'O':'M35 0C-12 0 -12 100 35 100S82 0 35 0Z',
'P':'M0 100V0H39C80 0 80 52 39 52H0',
'R':'M0 100V0H39C80 0 80 52 39 52H0M33 52L70 100',
'S':'M65 21C60 -11 2 -6 2 21C2 53 67 41 67 73C67 106 8 109 0 77',
'T':'M0 0H70M35 0V100',
'U':'M0 0V65C0 112 70 112 70 65V0',
'V':'M0 0L35 100L70 0',
'W':'M0 0L24 100L48 0L72 100L96 0',
'X':'M0 100L70 0M0 0L70 100',
'Y':'M0 0L35 50L70 0M35 50V100',
'0':'M33 0C-11 0 -11 100 33 100S77 0 33 0Z',
'2':'M0 24C0 -9 64 -10 64 23C64 56 0 61 0 100H67',
'-':'M0 62H35',
'a':'M3 46C10 21 53 26 53 44V100M53 54C53 61 0 51 0 81C0 109 43 102 53 84',
'c':'M53 44C45 22 0 18 0 65S47 105 53 83',
'd':'M53 0V100M53 45C43 19 0 24 0 65S43 111 53 85',
'e':'M53 88C46 105 0 112 0 65C0 19 54 19 54 64H0',
'k':'M0 0V100M0 76L46 31M19 57L51 100',
'o':'M27 30C-9 30 -9 100 27 100S63 30 27 30Z',
'p':'M0 30V125M0 45C10 19 53 24 53 65S10 111 0 85',
'r':'M0 31V100M0 59Q7 28 32 30',
's':'M46 42C42 27 1 23 1 47C1 70 48 57 48 81C48 104 6 106 0 87',
'u':'M53 31V100M0 31V80C0 111 47 103 53 76',
'w':'M0 31L18 100L38 31L58 100L76 31',
' ':'',
'レ':'M12 4V94Q67 75 88 37',
'コ':'M6 16H83V92M6 85H83',
'ー':'M0 50H88',
'ド':'M20 0V97M20 31L78 59M58 5L68 21M77 0L87 16',
'ン':'M5 12L36 33M5 90Q73 76 86 20',
'ピ':'M8 6V72Q8 94 78 86M8 45Q50 41 74 24M77 -4a9 9 0 1 0 0 18a9 9 0 1 0 0 -18',
'ュ':'M17 35H65L60 87M5 88H88',
'タ':'M29 2Q17 30 2 42M25 15H84Q74 73 15 95M25 39L59 63',
'プ':'M2 16H71Q63 74 20 92M83 -5a9 9 0 1 0 0 18a9 9 0 1 0 0 -18',
'ッ':'M10 34L20 56M39 28L46 50M78 34Q71 82 26 95',
'シ':'M12 4L38 15M3 33L30 44M10 91Q67 81 88 25',
'カ':'M2 24H83Q82 73 74 90L51 89M38 2Q36 65 3 91',
'セ':'M3 32L91 22L68 54M25 4V77Q25 94 86 86',
'ト':'M22 0V97M22 31L78 58',
}

def _word(s,x,y,w,h,weight=13,gap=25):
    out,advance=[],0
    for ch in s:
        if ch!=' ':
            out.append(_xf(_line(_TYPE[ch],weight,False),advance,0))
        advance+=dict(I=0,W=96,M=80,r=32,w=76).get(ch,90 if ord(ch)>127 else
                     (52 if ch.islower() else (35 if ch in ' -' else 70)))+gap
    return _xf(''.join(out),x,y,w/(advance-gap),h/100)

def _port(name):
    if name in ('power','cass'):
        g = _line('M500 198a302 302 0 1 1 0 604a302 302 0 1 1 0 -604',44)
        g += _box(439,197,122,92,6)
        def plug(x,y,a):
            return f'<g transform="translate({x} {y}) rotate({a})">'+_circle(0,0,38)+_box(-15,-80,30,160,5)+'</g>'
        if name=='power':
            pins=[(371,387,72),(629,387,-72),(500,497,90),(350,565,0),(650,565,0),(500,661,0)]
        else:
            pins=[(373,371,60),(627,371,-60),(500,456,0),(353,492,60),(647,492,-60),
                  (390,612,32),(610,612,-32),(500,643,0)]
        return g+''.join(plug(*pin) for pin in pins)
    g = _line('M412 195A314 314 0 1 0 588 195',41)
    g += _path('M413 258A248 248 0 1 0 587 258V359H413Z'
               'M329 403h57v72h-57ZM469 403h57v72h-57ZM610 403h57v72h-57Z'
               'M315 523h79v54h-79ZM460 523h79v54h-79ZM605 523h79v54h-79Z'
               'M381 617H619V670H381Z')
    return g

def _logo():
    out=''
    # Five softly square legends with knockout counters revealing the base resin.
    for n,d in enumerate([
           'M282 60H75Q24 60 24 111V206Q24 257 75 257H304V136H102V180H260V213H75Q68 213 68 206V111Q68 104 75 104H282Z',
           'M33 63V199Q33 257 91 257H279V213H91Q77 213 77 199V63Z',
           'M77 60H243Q293 60 293 111V206Q293 257 243 257H77Q27 257 27 206V111Q27 60 77 60ZM77 104H243Q249 104 249 111V206Q249 213 243 213H77Q71 213 71 206V111Q71 104 77 104Z',
           'M30 62V223Q30 288 94 243L287 79L254 47L74 201V62Z',
           'M279 60H84Q30 60 30 111V208Q30 257 84 257H279V213H84Q74 213 74 208V180H269V136H74V111Q74 104 84 104H279Z']):
        out+=_xf(_path('M15 0H305Q320 0 320 15V305Q320 320 305 320H15Q0 320 0 305V15Q0 0 15 0Z'+d),n*353,0)
    return _xf(out,584,340)

def _reel(x,y,r):
    return _xf(_path('M-14 -83V-102H14V-83A84 84 0 0 1 79 28L94 37L80 62L65 53A84 84 0 0 1 -65 53L-80 62L-94 37L-79 28A84 84 0 0 1 -14 -83ZM0 -26A26 26 0 1 0 0 26A26 26 0 1 0 0 -26Z'),x,y,r/100,r/100)

def top(icon,ink):
    ar=AR[UNITS[icon]]
    if icon in ('power','cass','rc','rl'):
        g=_port(icon)
    elif icon in ('rec','rec125','rec15'):
        g=_xf(_circle(88,88,87)+_word('REC',231,7,505,162,14,24),500*ar-368,412)
    elif icon=='hx':
        g=_line('M270 263V454M460 263V454M270 359H460M543 263L728 454M728 263L543 454M270 565Q270 520 317 520H414Q460 520 460 565V582Q460 616 412 616H318Q270 616 270 656V711H460M618 520H657Q730 520 730 616T657 711H618Q545 711 545 616T618 520Z',32,False)
    elif icon=='back':
        g=_path('M691 593L1282 393V506H1809V593Z')
    elif icon=='tab':
        g=_line('M253 500H430M341 411V589M530 500H727M1002 416A148 148 0 1 0 1002 584M880 500H1210M1310 500H1487',36)
        g+=_circle(880,500,73)
    elif icon=='printer':
        g=_line('M929 326H284V674H1846V326H1201',32,False)
        g+=_box(284,421,134,158)+_box(1712,421,134,158)
        g+=''.join(_circle(565+i*143,y,19) for i in range(8) for y in (433,567))
    elif icon=='glove':
        g=_logo()
    elif icon=='speaker':
        g=''.join(_circle(315+i*142,j*139+222,47) for i in range(17) for j in range(5))
    elif icon=='computer':
        g=_line('M241 327V273H2659V327M277 273V318M1450 273V318M2623 273V318',22,False)
        ports='M236 372H2664V534H2569V677H331V534H236ZM480 409H662V568H480ZM795 409H977V568H795ZM1109 482H1403V568H1109Z'
        for cx,cy,r in [(1554,513,65),(1750,513,65),(1986,477,42),(2124,477,42),(2330,518,54)]:
            ports+=f'M{cx-r} {cy}a{r} {r} 0 1 1 {r*2} 0a{r} {r} 0 1 1 {-r*2} 0Z'
        g+=_path(ports)
    elif icon=='push':
        g=_line('M220 256H1170M220 369H1170M220 482H1170',46)
        g+=_word('PUSH',207,588,745,167,11,30)
    elif icon=='drive':
        g=_path('M135 111H1255V397H135ZM207 238H462V287H207ZM518 141H920V374H518ZM977 227H1225V374H977Z'
                'M135 465H1255V889H135ZM230 542H916V493H1197V701H1178V797H996V854H439V797H230V701H208V604H230Z')
    elif icon=='tape':
        g=_reel(500,517,218)
    elif icon=='tape15':
        g=_reel(545,517,218)+_reel(1215,517,218)
    else:
        raise KeyError(icon)
    return _ink(g,ink,1/ar)

def front(icon,ink):
    ar=3.6+4*(UNITS[icon]-1)
    text,span={'power':('Power',.74),'cass':('CASS',.72),'rc':('R-C',.53),'rl':('R-L',.51),
        'rec':('レコード',.85),'rec125':('レコード',.73),'rec15':('レコード',.62),
        'hx':('HAND',.72),'back':('Backspace',.56),'tab':('TABULATOR',.81),
        'printer':('PRINTER',.53),'glove':('GLOVE COMPUTER',.81),
        'speaker':('Loudspeaker',.51),'computer':('コンピューター',.64),
        'push':('プッシュ',.69),'drive':('HX-20',.55),
        'tape':('カセット',.83),'tape15':('CASSETTE',.78)}[icon]
    w=ar*1000
    start=(1-span)*w*.5
    if icon=='hx':
        g=_word('HAND',start,163,span*w,248,15,25)+_word('HELD',start,490,span*w,248,15,28)
    elif icon=='power':
        g=_word(text,start,502,span*w,258,14,29)+_box(440,150,244,261)+_box(1510,150,244,261)
    elif icon=='printer':
        g=_word(text,start-340,297,span*w,330,13,34)+_box(start+span*w+112,305,296,323)
    elif icon=='back':
        g=_word(text,start+320,286,span*w,330,14,25)+_path('M1195 473L1598 350V422H1812V524H1598V596Z')
    elif icon=='speaker':
        g=_word(text,start+1340,273,span*w,330,14,24)+_line('M3032 290V488H678M1071 360L666 488L1071 616',65)
    else:
        g=_word(text,start,299,span*w,326,13,23 if ord(text[0])<128 else 17)
    return _ink(g,ink,1/ar)

if __name__=='__main__':
    from pathlib import Path
    from xml.etree import ElementTree
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 1040"><rect fill="#202021" width="1560" height="1040"/>']
    for n,name in enumerate(UNITS):
        x=260*(n%6)+130
        y=352*(n//6)
        for side,baseline,hh in [(top,50,150),(front,215,46)]:
            data=side(name,'#fcf1e0')
            ElementTree.fromstring(data)
            ar=AR[UNITS[name]] if side==top else 3.6+4*(UNITS[name]-1)
            ww=min(236,hh*ar)
            hh=ww/ar
            out+= [_box(x-ww/2,y+baseline+(150-hh)*.5 if side==top else y+baseline,ww,hh,5).replace('/>',' fill="#9c392a"/>'),
                   _xf(data,x-ww/2,y+baseline+(150-hh)*.5 if side==top else y+baseline,ww/1000,hh/1000)]
    Path(__file__).with_name('proof.svg').write_text(''.join(out)+'</svg>',encoding='utf-8')
