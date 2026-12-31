"""Vector details for the Kick75 photo model. All coordinates are model pixels."""
import math
import random


def n(value):
    return f'{value:.3f}'.rstrip('0').rstrip('.') or '0'


def path(d, fill='none', attrs=''):
    return f'<path d="{d}" fill="{fill}" {attrs}/>'


def rect(x, y, w, h, radius, fill, attrs=''):
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" '
            f'rx="{n(radius)}" fill="{fill}" {attrs}/>')


def circle(x, y, radius, fill, attrs=''):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(radius)}" fill="{fill}" {attrs}/>'


def use(name):
    return f'<use xlink:href="#{name}"/>'


def gradient(name, coords, stops):
    attr = ' '.join(f'{key}="{n(val)}"' for key, val in zip(('x1','y1','x2','y2'),coords))
    inner = ''.join(f'<stop offset="{n(at)}" stop-color="{color}" stop-opacity="{n(opacity)}"/>'
                    for at,color,opacity in stops)
    return f'<linearGradient id="{name}" {attr}>{inner}</linearGradient>'


def squircle(x, y, w, h, radius):
    """Continuous, broadly rounded shoulders with long straight sides on the wide moulds."""
    r = min(radius, min(w,h)*.45)
    k = r*.68
    a,b=x+w,y+h
    return (f'M{n(x+r)} {n(y)}H{n(a-r)}C{n(a-r+k)} {n(y)} {n(a)} {n(y+r-k)} {n(a)} {n(y+r)}'
            f'V{n(b-r)}C{n(a)} {n(b-r+k)} {n(a-r+k)} {n(b)} {n(a-r)} {n(b)}'
            f'H{n(x+r)}C{n(x+r-k)} {n(b)} {n(x)} {n(b-r+k)} {n(x)} {n(b-r)}'
            f'V{n(y+r)}C{n(x)} {n(y+r-k)} {n(x+r-k)} {n(y)} {n(x+r)} {n(y)}Z')


def materials():
    v=(0,0,0,1); h=(0,0,1,0); diag=(0,0,1,.85)
    gs=[
        # Keep the green corner inserts separate from the clear PC and its supports.
        gradient('pc-skin',diag,[(0,'#c8cdcc',.54),(.14,'#f4f6f5',.51),(.45,'#e5e8e9',.49),
                                 (.77,'#f0f2f3',.52),(1,'#c0c6c5',.52)]),
        gradient('pc-depth',v,[(0,'#909693',.56),(.06,'#c4c9c8',.30),(.39,'#e2e5e6',.18),
                               (.76,'#cbcfd0',.31),(.90,'#b5babc',.52),(1,'#838889',.60)]),
        gradient('pc-lip',v,[(0,'#ffffff',.56),(.13,'#e9eeef',.27),(.6,'#a4abab',.35),(1,'#6e7777',.72)]),
        gradient('pc-edge-tint',v,[(0,'#37ab42',0),(.24,'#37ab42',.84),(.65,'#37ab42',.58),(1,'#37ab42',0)]),
        gradient('rib',v,[(0,'#777e80',.35),(.14,'#f5f7f7',.5),(.41,'#f8fafa',.63),
                          (.75,'#e1e4e4',.37),(1,'#828a8b',.48)]),
        gradient('dish',h,[(0,'#ffffff',.11),(.18,'#ffffff',.04),(.47,'#727579',.045),
                           (.75,'#d8dadd',.025),(1,'#ffffff',.12)]),
        gradient('dish-depth',v,[(0,'#ffffff',.13),(.12,'#ffffff',.03),(.70,'#7b7d80',.026),(1,'#f7f9fa',.10)]),
        # The long space bar is convex, so the strip reflection runs across its crown.
        gradient('space-crown',v,[(0,'#ffffff',.17),(.18,'#ffffff',.01),(.42,'#ffffff',.02),
                                  (.68,'#ffffff',.075),(1,'#2c2e30',.09)]),
        gradient('red-dial',diag,[(0,'#fa6055',1),(.22,'#ef3d35',1),(.56,'#e4312b',1),(1,'#ce261f',1)]),
        gradient('red-socket',diag,[(0,'#b52424',1),(.24,'#f74a39',1),(.67,'#b51d1d',1),(1,'#720f16',1)]),
        gradient('red-dial-wall',h,[(0,'#c52a22',1),(.23,'#9d160e',1),(.45,'#6a0a09',1),
                                    (.73,'#ba1f17',1),(.93,'#f0473c',1),(1,'#b8120d',1)]),
        gradient('diffuser',h,[(0,'#bfc5c8',.93),(.36,'#f3f5f6',.97),(.68,'#e5e9e9',.98),(1,'#bac0c2',.94)]),
        gradient('crown-rim',diag,[(0,'#ffffff',.45),(.46,'#ffffff',.25),(.7,'#d7dadd',.12),(1,'#cdd0d3',.05)]),
        gradient('badge',h,[(0,'#9da2a4',1),(.2,'#d3d7d8',1),(.75,'#bdc1c2',1),(1,'#85898c',1)])]
    sides={'back':('#f6f7f8',.28),'left':('#62686c',.24),
           'right':('#404345',.31),'front':('#25282b',.42)}
    for side,(color,opacity) in sides.items():
        gs.append(gradient('wall-'+side,v,[(0,color,opacity),(1,color,opacity)]))
    # Each rounded corner rolls continuously between the adjacent normals.
    for corner,first,last,axis in [('nw','back','left',(1,0,0,1)),('ne','back','right',(0,0,1,1)),
                                   ('se','right','front',(1,0,0,1)),('sw','left','front',(0,0,1,1))]:
        gs.append(gradient('wall-'+corner,axis,[(0,*sides[first]),(.13,*sides[first]),(.87,*sides[last]),(1,*sides[last])]))
    rng=random.Random(75)
    flecks=[]
    for _ in range(230):
        x,y=rng.uniform(0,29),rng.uniform(0,29)
        flecks.append(circle(x,y,rng.uniform(.10,.42),rng.choice(('#ffffff','#464b4e')),
                             f'opacity="{n(rng.uniform(.07,.24))}"'))
    gs.append('<pattern id="grain" width="29" height="29" patternUnits="userSpaceOnUse">'+''.join(flecks)+'</pattern>')
    gs.append('<filter id="frost" x="-15%" y="-35%" width="130%" height="170%" '
              'color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation=".85"/></filter>')
    return ''.join(gs)


def text_outline(glyphs, text, x, baseline, em, max_width, tracking=0, center=False, ink='currentColor', weight=0):
    if not text:
        return ''
    advance=sum(glyphs[c][0] for c in text)+tracking*(len(text)-1)
    sx=min(em/100,max_width/advance)
    origin=x-advance*sx/2 if center else x
    pieces=[]; at=0
    for c in text:
        if glyphs[c][1]:
            pieces.append(f'<g transform="translate({n(at)} 0)">{use("letter-"+str(ord(c)))}</g>')
        at+=glyphs[c][0]+tracking
    stroke = f' stroke="{ink}" stroke-width="{n(weight*100/em)}" stroke-linejoin="round"' if weight else ''
    return (f'<g fill="{ink}"{stroke} transform="translate({n(origin)} {n(baseline)}) '
            f'scale({n(sx)} {n(em/100)})">'+''.join(pieces)+'</g>')


def media_symbol(number):
    # Outlines occupy a 22 × 22 box, above the left-aligned F-row legends.
    def stroke(d):
        return path(d,'none','stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"')
    if number in (1,2):
        rays=[]
        for i in range(8):
            rad=math.pi*i/4
            a=7.0 if number==2 else 6.5
            b=10.0 if number==2 else 8.3
            rays.append(f'M{n(11+a*math.cos(rad))} {n(11+a*math.sin(rad))}L{n(11+b*math.cos(rad))} {n(11+b*math.sin(rad))}')
        return circle(11,11,4 if number==2 else 3.5,'none','stroke="currentColor" stroke-width="1.7"')+stroke(''.join(rays))
    if number==3:
        return stroke('M3 3H11Q13 3 13 5V7Q13 9 11 9H3Q1 9 1 7V5Q1 3 3 3Z M4 13H9Q11 13 11 15V17Q11 19 9 19H4Q2 19 2 17V15Q2 13 4 13Z M16 8Q16 6 18 6H19Q21 6 21 8V17Q21 19 19 19H18Q16 19 16 17Z')
    if number==4:
        return circle(8.7,8.6,6.2,'none','stroke="currentColor" stroke-width="1.9"')+stroke('M13.3 13.5L20 20')
    if number==5:
        return stroke('M7.5 8.4V5.6Q7.5 2 11 2Q14.5 2 14.5 5.6V8.4Q14.5 12 11 12Q7.5 12 7.5 8.4Z M4.5 10Q5.5 16 11 16Q16.5 16 17.5 10 M11 16V20 M8.5 20H13.5')
    if number==6:
        return stroke('M4 15H18C15 12 16 7 14 5C12.5 3 9.5 2.6 7.5 5C5.6 7 7 12 4 15Z M9 18Q11 21 13 18')
    if number in (7,9):
        tri=stroke('M1 11Q.3 10 1.6 9L7.7 4.6Q9 3.8 9 6V16Q9 18 7.7 17.3L1.6 12.5Q1 12 .9 11Z M12 11Q11.3 10 12.6 9L18.7 4.6Q20 3.8 20 6V16Q20 18 18.7 17.3L12.6 12.5Q12 12 12 11Z')
        return tri if number==7 else '<g transform="translate(21 0) scale(-1 1)">'+tri+'</g>'
    if number==8:
        return stroke('M1.8 5Q1.8 3.4 3.2 4.4L10 10Q11 11 10 12L3.2 17.6Q1.8 18.6 1.8 17Z M14 4.5V17.5 M19 4.5V17.5')
    speaker=stroke('M2 8Q1 8 1 10V12Q1 14 3 14L5.5 14L10 18Q12 19.6 12 17V5Q12 2.4 10 4L5.5 8Z')
    if number==10: return speaker+stroke('M1 20L19 2')
    speaker+=stroke('M16 8Q18 11 16 14')
    if number==12: speaker+=stroke('M19 5.3Q23.3 11 19 16.7')
    return speaker


def dial(cx,cy,r):
    # Millimetre contour at the upper shoulder of originals/engineering/knob.3mf
    # (z = 10.503). Use the diagonal orientation in the low-profile plan.
    face=('M1.884 -5.025L3.026 -6.166A2.221 2.221 0 0 1 6.166 -3.026'
          'L5.025 -1.884A2.664 2.664 0 0 0 5.025 1.884'
          'L6.166 3.026A2.221 2.221 0 0 1 3.026 6.166'
          'L1.884 5.025A2.664 2.664 0 0 0 -1.884 5.025'
          'L-3.026 6.166A2.221 2.221 0 0 1 -6.166 3.026'
          'L-5.025 1.884A2.664 2.664 0 0 0 -5.025 -1.884'
          'L-6.166 -3.026A2.221 2.221 0 0 1 -3.026 -6.166'
          'L-1.884 -5.025A2.664 2.664 0 0 0 1.884 -5.025Z')
    return (f'<g transform="translate({n(cx)} {n(cy)})">'
            +circle(0,1,r,'#404347','opacity=".70"')+circle(0,0,r-1.3,'#c6cbcc')
            +f'<g transform="scale({n(72/19.05)})">'
            +circle(0,0,9.483,'#841814')+circle(0,-.23,9.15,'url(#red-socket)')
            +path(face,'#630c06','transform="translate(-.45 .72)" opacity=".88" filter="url(#frost)"')
            +''.join(path(face,'url(#red-dial-wall)',f'transform="translate({n(i*.10)} {n(-i*.13)})"') for i in range(8))
            +path(face,'url(#red-dial)','transform="translate(.8 -1.04)" stroke="url(#crown-rim)" stroke-width=".35"')
            +'</g>'
            +'</g>')


def case_art(design, glyphs):
    W,H=design['width'],design['height']
    # Measured features are expressed in the rectified 1260 × 540 reference coordinate system.
    knots=design['keys']
    grouped=[]
    for y in sorted({k['y'] for k in knots}):
        runs=[]
        for key in sorted((k for k in knots if k['y']==y),key=lambda k:k['x']):
            if not runs or key['x']>runs[-1][0]+runs[-1][2]+2:
                runs.append([key['x'],y,key['w'],key['h']])
            else:
                runs[-1][2]=key['x']+key['w']-runs[-1][0]
        grouped.extend(runs)
    def cutouts(margin):
        return ''.join(rect(x-margin,y-margin,w+2*margin,h+2*margin,2.8,'black') for x,y,w,h in grouped)
    cuts=cutouts(.6)
    definitions=(f'<clipPath id="pc-outline">{path(squircle(6,2,W-15,H-8,61),"white")}</clipPath>'
                 f'<mask id="pc-cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                 +rect(0,0,W,H,0,'white')+cuts+'</mask>')
    outer=squircle(6,2,W-15,H-8,61)
    inner=squircle(14,10,W-31,H-26,55)
    shell=path(outer,'url(#pc-depth)')
    # Frosted walls reveal the lower case struts and the openings of the screw bosses.
    ribs=[]
    for y,dh in [(19,14),(H-39,16)]:
        bottom=y>H/2
        ribs.append(rect(39,y-5,W-80,dh+11,13,'#596064','opacity=".88"' if bottom else 'opacity=".53"'))
        ribs.append(rect(47,y-3,W-95,dh+6,11,'#b5bbbc','opacity=".76"' if bottom else 'opacity=".66"'))
        for x,end in [(113,355),(500,748),(888,1137)]:
            ribs.append(rect(x-3,y-2,end-x+6,dh+5,dh*.60,'#6d7478','opacity=".63"'))
            ribs.append(rect(x,y,end-x,dh,dh*.5,'url(#rib)'))
            ribs.append(rect(x+4,y+1.5,end-x-8,1.7,.85,'#ffffff','opacity=".55"'))
        for x in (58,436,818,1192):
            cy=y+dh*.6
            ribs.append(circle(x,cy,11.0,'#d3d7d9','opacity=".78"'))
            ribs.append(circle(x,cy+.5,8.0,'#474d51','opacity=".85"'))
            ribs.append(circle(x+1.0,cy+.7,5.3,'#9b9fa1','opacity=".73"'))
            ribs.append(path(f'M{n(x-1.7)} {n(cy-1.3)}l3.2 2.7','none','stroke="#464b4f" stroke-opacity=".57" stroke-width="1.15"'))
    ribs.append(rect(13,94,10,276,4.5,'url(#pc-lip)','opacity=".78"'))
    ribs.append(rect(W-30,98,10,243,4.4,'url(#pc-lip)','opacity=".82"'))
    for x in (27, W-40):
        ribs.append(path(f'M{n(x)} 126V334Q{n(x)} 350 {n(x+4)} 359','none','stroke="#e8ebec" stroke-width="2.4" stroke-opacity=".52"'))
    shell+='<g filter="url(#frost)">'+''.join(ribs)+'</g>'
    shell+=path(outer,'url(#pc-skin)')
    shell+=path(outer,'url(#grain)','opacity=".52"')
    # The PC fascia has a rolled depression around the separate switch banks.
    for x,y,w,h in grouped:
        shell+=rect(x-1.2,y-1.2,w+2.4,h+2.4,3.7,'none','stroke="#656a6d" stroke-width="3.4" stroke-opacity=".43"')
        shell+=rect(x-2.9,y-2.9,w+5.8,h+5.8,4.7,'none','stroke="#ffffff" stroke-width="1.15" stroke-opacity=".42"')
    shell+=path(inner,'none','stroke="#ffffff" stroke-width="1.7" stroke-opacity=".47"')
    shell+=path(outer,'none','stroke="#8c9596" stroke-width="4.4" stroke-opacity=".65"')
    shell+=path(squircle(8.6,4.8,W-20,H-14,59),'none','stroke="#ffffff" stroke-width="1.1" stroke-opacity=".66"')
    shell+=path(f'M43 {H-23}Q27 {H-26} 21 {H-47} M57 {H-14}H{W-65}','none','stroke="#697073" stroke-opacity=".60" stroke-width="2.6"')
    shell+=path(f'M20 {H-46}Q28 {H-17} 59 {H-17}H{W-66}Q{W-33} {H-17} {W-23} {H-46}',
                'none','stroke="#646a6c" stroke-opacity=".58" stroke-width="3.8"')
    insert=f'M9 63C9 24 28 5 67 5 M{W-70} 5C{W-31} 5 {W-12} 24 {W-12} 63'
    for side in ('', f' transform="translate(0 {H-4}) scale(1 -1)"'):
        shell+=path(insert,'none','stroke="url(#pc-edge-tint)" stroke-width="4" stroke-linecap="round"'+side)
    art='<g mask="url(#pc-cut)" clip-path="url(#pc-outline)">'+shell+'</g>'
    # Narrow printed vertical legends on the left rail.
    def slug(txt,x,y,w,h,solid):
        bg=rect(0,0,w,h,h/2,'#e4e8eb' if solid else '#70777a',
                'opacity=".81"' if solid else 'fill-opacity=".45" stroke="#fdfefe" stroke-width=".9" stroke-opacity=".80"')
        return (f'<g transform="translate({n(x)} {n(y)}) rotate(-90)">'+bg+
                text_outline(glyphs,txt,w/2,h*.72,h*.70,w-5,1.5,True,'#53575b' if solid else '#ffffff')+'</g>')
    art+=slug('KICK75',24,462,37,11,True)+slug('LOW PROFILE',24,422,68,11,False)
    # Recess beside the arrow cluster with the status light off.
    badge=design['anchors']['badge']
    bx,by,bw,bh=(badge[s] for s in ('x','y','w','h'))
    led=design['anchors']['led']
    lx,ly=led['cx'],led['cy']
    subtle=text_outline(glyphs,'LOW',1132,by+28,7.6,45,4,False,'#656a6d')+text_outline(glyphs,'PROFILE',1132,by+42,7.6,57,4,False,'#656a6d')
    art+='<g filter="url(#frost)" opacity=".30">'+subtle+'</g>'
    art+=rect(lx-8,ly-29,16,58,8,'#808a8d','opacity=".38" filter="url(#frost)"')
    art+=rect(lx-6.7,ly-27.4,13.4,54.8,6.7,'url(#diffuser)')
    art+=rect(bx,by+2,bw+1,bh,4,'#55595a','opacity=".72"')
    art+=rect(bx,by,bw,bh,3.8,'url(#badge)')
    pixels=['11001','00101','10011','00000','10011','10101','01001','10110','10001','11000']
    for yi,row in enumerate(pixels):
        for xi,bit in enumerate(row):
            if bit=='1':art+=rect(bx+6+xi*4.4,by+9+yi*5,bw*.123,4.9,.28,'#51575a')
    knob=design['anchors']['knob']
    art+=dial(knob['cx'],knob['cy'],knob['radius'])
    dark=''.join(rect(x-1,y-.7,w+2,h+1.4,3.2,'#34393c') for x,y,w,h in grouped)
    return definitions+f'<g id="kick-case">{art}</g><g id="kick-clear">{use("kick-case")}</g><g id="kick-dark">{dark}{use("kick-case")}</g>'
