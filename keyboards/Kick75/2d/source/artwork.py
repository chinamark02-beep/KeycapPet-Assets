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
        gradient('pc-skin',diag,[(0,'#929c87',.54),(.14,'#cbc8b2',.51),(.45,'#b2b09e',.49),
                                 (.77,'#c2bfaa',.52),(1,'#8b9782',.52)]),
        gradient('pc-depth',v,[(0,'#5d655c',.56),(.06,'#91988d',.30),(.39,'#ced0ba',.18),
                               (.76,'#929888',.31),(.90,'#878d7e',.52),(1,'#4b5148',.60)]),
        gradient('pc-lip',v,[(0,'#fffbe7',.56),(.13,'#c3cab7',.27),(.6,'#798077',.35),(1,'#525d55',.72)]),
        gradient('pc-edge-tint',v,[(0,'#4c7666',0),(.24,'#4c7666',.57),(.65,'#4c7666',.35),(1,'#4c7666',0)]),
        gradient('rib',v,[(0,'#5c665d',.35),(.14,'#d9dfcc',.5),(.41,'#d0d2bf',.63),
                          (.75,'#cdd0ba',.37),(1,'#6e756b',.48)]),
        gradient('dish',h,[(0,'#fffff2',.11),(.18,'#fffbea',.04),(.47,'#716c5b',.045),
                           (.75,'#d5d6be',.025),(1,'#faf9e8',.12)]),
        gradient('dish-depth',v,[(0,'#ffffff',.13),(.12,'#f7f4dc',.03),(.70,'#807b68',.026),(1,'#ece7cf',.10)]),
        gradient('red-dial',diag,[(0,'#e33839',1),(.25,'#d32b32',1),(.72,'#c7262e',1),(1,'#bd2028',1)]),
        gradient('red-socket',diag,[(0,'#a31d23',1),(.24,'#cd2d32',1),(.67,'#a31922',1),(1,'#6d1017',1)]),
        gradient('red-dial-wall',diag,[(0,'#cb262c',1),(.38,'#b31a21',1),(.72,'#98131e',1),(1,'#79121b',1)]),
        gradient('crown-rim',diag,[(0,'#fffef3',.37),(.46,'#faf5e3',.22),(.7,'#d7d7c7',.12),(1,'#d2d0ba',.05)]),
        gradient('badge',h,[(0,'#a4a59b',1),(.2,'#cccfc2',1),(.75,'#bec2b6',1),(1,'#8d9289',1)])]
    sides={'back':('#e1ddc9',.28),'left':('#666859',.24),
           'right':('#3d433d',.31),'front':('#252921',.42)}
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
        flecks.append(circle(x,y,rng.uniform(.10,.42),rng.choice(('#fffbe8','#484d44')),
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
    # The raised soft-cross badge sits off the circular, two-tone aluminium surround.
    face='M-9 -27C-8 -34 -1 -37 5 -35C11 -33 11 -27 12 -21C13 -16 16 -13 22 -12C29 -11 35 -9 36 -3C37 4 32 8 24 9L19 10Q11 11 10 19C9 27 8 32 2 35C-5 37 -10 32 -11 25L-12 19Q-13 11 -21 10C-29 9 -35 6 -35 0C-36 -6 -31 -10 -23 -11L-18 -12Q-11 -13 -10 -19Z'
    return (f'<g transform="translate({n(cx)} {n(cy)}) scale({n(r/40)})">'
            +circle(0,1,40,'#404643','opacity=".70"')+circle(0,0,38.8,'#9da59d')
            +circle(-.6,-.5,37.4,'#70191e')+circle(-1,-1,35.8,'url(#red-socket)')
            +path(face,'#600911','transform="translate(-3.4 3.4) rotate(6) scale(.97)" opacity=".85" filter="url(#frost)"')
            +''.join(path(face,'url(#red-dial-wall)',f'transform="translate({n(4-i)} {n(-4+i*.83)}) rotate(6) scale(.94)"') for i in range(7,-1,-1))
            +path(face,'url(#red-dial)','transform="translate(4 -4) rotate(6) scale(.94)"')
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
        ribs.append(rect(39,y-5,W-80,dh+11,13,'#43463a','opacity=".88"' if bottom else 'opacity=".53"'))
        ribs.append(rect(47,y-3,W-95,dh+6,11,'#858777','opacity=".76"' if bottom else 'opacity=".66"'))
        for x,end in [(113,355),(500,748),(888,1137)]:
            ribs.append(rect(x-3,y-2,end-x+6,dh+5,dh*.60,'#575f52','opacity=".63"'))
            ribs.append(rect(x,y,end-x,dh,dh*.5,'url(#rib)'))
            ribs.append(rect(x+4,y+1.5,end-x-8,1.7,.85,'#e1e2ca','opacity=".55"'))
        for x in (58,436,818,1192):
            cy=y+dh*.6
            ribs.append(circle(x,cy,11.0,'#c1c1a9','opacity=".78"'))
            ribs.append(circle(x,cy+.5,8.0,'#56594b','opacity=".85"'))
            ribs.append(circle(x+1.0,cy+.7,5.3,'#929880','opacity=".73"'))
            ribs.append(path(f'M{n(x-1.7)} {n(cy-1.3)}l3.2 2.7','none','stroke="#626e60" stroke-opacity=".57" stroke-width="1.15"'))
    ribs.append(rect(13,94,10,276,4.5,'url(#pc-lip)','opacity=".78"'))
    ribs.append(rect(W-30,98,10,243,4.4,'url(#pc-lip)','opacity=".82"'))
    for x in (27, W-40):
        ribs.append(path(f'M{n(x)} 126V334Q{n(x)} 350 {n(x+4)} 359','none','stroke="#c6cbb9" stroke-width="2.4" stroke-opacity=".52"'))
    shell+='<g filter="url(#frost)">'+''.join(ribs)+'</g>'
    shell+=path(outer,'url(#pc-skin)')
    shell+=path(outer,'url(#grain)','opacity=".52"')
    # The PC fascia has a rolled depression around the separate switch banks.
    for x,y,w,h in grouped:
        shell+=rect(x-1.2,y-1.2,w+2.4,h+2.4,3.7,'none','stroke="#5f5e54" stroke-width="3.4" stroke-opacity=".43"')
        shell+=rect(x-2.9,y-2.9,w+5.8,h+5.8,4.7,'none','stroke="#e8e4d4" stroke-width="1.15" stroke-opacity=".42"')
    shell+=path(inner,'none','stroke="#e4e7d4" stroke-width="1.7" stroke-opacity=".47"')
    shell+=path(outer,'none','stroke="#718477" stroke-width="4.4" stroke-opacity=".65"')
    shell+=path(squircle(8.6,4.8,W-20,H-14,59),'none','stroke="#e6e8dc" stroke-width="1.1" stroke-opacity=".66"')
    shell+=path(f'M43 {H-23}Q27 {H-26} 21 {H-47} M57 {H-14}H{W-65}','none','stroke="#545a4b" stroke-opacity=".60" stroke-width="2.6"')
    shell+=path(f'M20 {H-46}Q28 {H-17} 59 {H-17}H{W-66}Q{W-33} {H-17} {W-23} {H-46}',
                'none','stroke="#55574a" stroke-opacity=".58" stroke-width="3.8"')
    shell+=path(f'M8 103V68Q8 11 61 5 M{W-105} 4Q{W-19} -2 {W-11} 63',
                'none','stroke="url(#pc-edge-tint)" stroke-width="5" stroke-linecap="round"')
    art='<g mask="url(#pc-cut)" clip-path="url(#pc-outline)">'+shell+'</g>'
    # Narrow printed vertical legends on the left rail.
    def slug(txt,x,y,w,h,solid):
        bg=rect(0,0,w,h,h/2,'#c5c4ab' if solid else 'none',
                'opacity=".81"' if solid else 'stroke="#dbdcc5" stroke-width=".9" stroke-opacity=".80"')
        return (f'<g transform="translate({n(x)} {n(y)}) rotate(-90)">'+bg+
                text_outline(glyphs,txt,w/2,h*.72,h*.70,w-5,1.5,True,'#63665b' if solid else '#e2e0cc')+'</g>')
    art+=slug('KICK75',24,462,37,11,True)+slug('LOW PROFILE',24,422,68,11,False)
    # Recess beside the arrow cluster, with the side marker and a lit pink diffuser.
    badge=design['anchors']['badge']
    bx,by,bw,bh=(badge[s] for s in ('x','y','w','h'))
    led=design['anchors']['led']
    lx,ly=led['cx'],led['cy']
    subtle=text_outline(glyphs,'LOW',1132,by+28,7.6,45,4,False,'#666b61')+text_outline(glyphs,'PROFILE',1132,by+42,7.6,57,4,False,'#666b61')
    art+='<g filter="url(#frost)" opacity=".30">'+subtle+'</g>'
    art+=rect(lx-11,ly-32,23,62,11,'#eb6978','opacity=".48" filter="url(#frost)"')
    art+=rect(lx-8,ly-29,16,56,7.6,'#f5657c','opacity=".94"')
    art+=rect(lx-4.4,ly-27,10,52,4.5,'#ff315a')+rect(lx-2.4,ly-25,4,48,2,'#ff4967')
    art+=rect(bx,by+2,bw+1,bh,4,'#575c53','opacity=".72"')
    art+=rect(bx,by,bw,bh,3.8,'url(#badge)')
    pixels=['11001','00101','10011','00000','10011','10101','01001','10110','10001','11000']
    for yi,row in enumerate(pixels):
        for xi,bit in enumerate(row):
            if bit=='1':art+=rect(bx+6+xi*4.4,by+9+yi*5,bw*.123,4.9,.28,'#575d55')
    knob=design['anchors']['knob']
    art+=dial(knob['cx'],knob['cy'],knob['radius'])
    dark=''.join(rect(x-1,y-.7,w+2,h+1.4,3.2,'#363c39') for x,y,w,h in grouped)
    return definitions+f'<g id="kick-case">{art}</g><g id="kick-clear">{use("kick-case")}</g><g id="kick-dark">{dark}{use("kick-case")}</g>'
