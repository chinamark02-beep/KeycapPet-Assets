"""Rebuild 80 native vectors and an ANSI kit. Run on Windows with -B.
Only physical coordinates/shape IDs and keycodes come from the adjacent EVO75 kit.
Measurements of printed shapes are relative to the dished key crown in star.jpg.
"""
import sys, json
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'TUT-Admin'))
from press import glyph,g,p,l,circle,box

palette={'snow':'#F2F3F5','graphite':'#919197','citrus':'#F45521','lemon':'#FFD400','azure':'#5072F3','lime':'#91D933'}
accents={'Digit1':'citrus','Digit2':'lemon','Digit3':'azure','ArrowUp':'citrus','ArrowLeft':'lemon','ArrowDown':'lime','ArrowRight':'azure'}
dark=set('Escape F5 F6 F7 F8 Backspace Tab Backslash CapsLock Enter ShiftLeft ShiftRight ControlLeft MetaLeft AltLeft AltRight Fn'.split())
def txt(s,x,y,w,h,ink,bold=False):
    d,a,b=glyph(s,'Arial',bold)
    return g(p(d,ink),f'translate({x} {y}) scale({w/a:.6f} {h/b:.6f})')

# Rounded terminal, uniform-stroke alphabet drawn for these caps.
oval='M14 0A14 14 0 1 0 14 28A14 14 0 1 0 14 0Z'
alphabet={
'A':'M0 28L12 0H13L25 28M5 18H20',
'B':'M0 0H13C26 0 26 13 13 13H0M13 13C28 13 28 28 14 28H0V0',
'C':'M25 6A14 14 0 1 0 25 22',
'D':'M0 0H10C28 0 28 28 10 28H0Z',
'E':'M21 0H0V28H21M0 13H19','F':'M21 0H0V28M0 13H19',
'G':'M25 6A14 14 0 1 0 27 16H18','H':'M0 0V28M22 0V28M0 14H22',
'I':'M0 0V28','J':'M19 0V18C19 31 3 31 0 22','K':'M0 0V28M21 0L0 20M9 12L22 28',
'L':'M0 0V28H20','M':'M0 28V0L14 24 28 0V28','N':'M0 28V0L23 28V0','O':oval,
'P':'M0 28V0H13C25 0 25 16 13 16H0','Q':oval+'M20 20L27 28',
'R':'M0 28V0H13C25 0 25 15 12 15H0M12 15Q19 15 21 28',
'S':'M21 5C16 -3 0 -2 0 7C0 16 22 11 22 21C22 30 5 31 0 22',
'T':'M0 0H23M11.5 0V28','U':'M0 0V17C0 32 22 32 22 17V0',
'V':'M0 0L12 28 24 0','W':'M0 0L9 28 18 4 27 28 36 0',
'X':'M0 0L23 28M0 28L23 0','Y':'M0 0L11 16 22 0M11 16V28','Z':'M0 0H24L0 28H24'}
# Additional icons on the function row.
def fnkey(i,c):
    if i<3:
        body=l('M7 0A7 7 0 1 0 -7 0A7 7 0 1 0 7 0Z',c,1.8)
        for n in range(8):
            body+=g(l('M0 -12V-14' if i==1 else 'M0 -11V-15',c,1.9),f'rotate({n*45})')
        body=g(body,'translate(30 32)')
    else:
        icons={
        3:'M1 0H19V12H1ZM5 16H20V24H5ZM24 3H39V23H24Z',
        4:'M21 10A10 10 0 1 0 1 10A10 10 0 1 0 21 10ZM18 17L28 27',
        5:'M5 6A5.5 5.5 0 0 1 16 6V13A5.5 5.5 0 0 1 5 13ZM0 13A10.5 10.5 0 0 0 21 13M10.5 24V30M4 30H17',
        6:'M14 0A15.5 15.5 0 1 0 30 21A15 15 0 0 1 14 0Z',
        7:'M0 10L19 0V20ZM19 10L38 0V20Z',
        8:'M0 0L19 10 0 20ZM25 0V20M35 0V20',
        9:'M0 0L19 10 0 20ZM19 0L38 10 19 20Z',
        10:'M0 6H7L17 0V22L7 16H0Z'
        }
        icons[11]=icons[10]+'M24 9Q26 11 24 13'
        icons[12]=icons[11]+'M29 5Q34 11 29 17M34 0Q43 11 34 22'
        body=g(l(icons[i],c,3 if i in range(5,9) else 1.9),'translate(17 17)')
    return body+txt('F'+str(i),16,68,28 if i<10 else 40,18,c,True)

# Custom Ticktype trademark with separate dot, interlocking T/t and stencil counters.
def tick(c):
    shapes=[
    'M3 1H28L25 9H19L12 29H2L9 9H0Z',
    'M30 13H41L36 29H24ZM39 6A5.8 5.8 0 1 0 27.4 6A5.8 5.8 0 1 0 39 6Z',
    'M69 18H55Q52 18 53 20Q54 22 58 22H69V29H57Q42 29 42 18Q42 7 55 7Q69 7 69 18Z',
    'M73 3H83V14L87 7H98L91 18 98 29H86L83 23V29H73Z',
    'M111 3H122L120 8H125L122 16H117L113 29H102L106 16H101L104 8H109Z',
    'M130 7H140L137 16Q136 20 141 20L145 7H155L145 36H134L137 29Q121 28 127 15Z',
    'M160 7H171Q185 7 183 20Q181 30 163 29L161 36H150ZM168 15L166 22Q173 22 173 18Q173 15 168 15Z',
    'M212 21H197Q200 24 210 23L209 29H200Q184 29 186 17Q188 6 201 6Q216 6 212 21ZM197 16H204Q203 10 197 16Z']
    return g(''.join(p(d,c) for d in shapes),'translate(39 40)')

def art(k,c):
    code=k['id']
    if code=='Space':return ''
    if code=='Escape':
        return g(p('M4 0H44V14H58V28H44V41H58V54H44V42H30V15L21 42H6L15 14H0Z',c),'translate(12 27)')
    if code[0]=='F' and code[1:].isdigit():return fnkey(int(code[1:]),c)
    if code.startswith('Key'):return g(l(alphabet[code[3]],c,4.62),'translate(16 11)')
    if code.startswith('Arrow'):
        x,y,a={'Up':(38,39,-90),'Down':(38,39,90),'Left':(46,54,180),'Right':(46,54,0)}[code[5:]]
        return g(p('M-24 -2.4H2L-3 -13 25 0 -3 13 2 2.4H-24Z',c),f'translate({x} {y}) rotate({a})')
    if code=='Enter':return tick(c)
    if code=='Tab':
        return (p('M14 22L39 10 34 19H65V24H34L39 34ZM65 88L40 76 45 85H14V90H45L40 100Z',c)
               +box(12,10,5,24,c,2)+box(62,76,5,24,c,2)+txt('Tab',16,46,45,19,c,True))
    if code=='CapsLock':
        return l('M22 48V45A12 12 0 0 1 46 45V48M20 48H48Q53 48 53 53V70Q53 75 48 75H20Q15 75 15 70V53Q15 48 20 48ZM34 60V66',c,4.2)
    if code.startswith('Shift'):
        return l('M32 29L53 51H43V69Q43 74 38 74H26Q21 74 21 69V51H11Z',c,4.2)+txt('Shift',64,46,58,19,c,True)
    if code=='Backspace':return p('M17 54L33 46V52H51V57H33V63Z',c)+txt('Backspace',58,44,137,23,c,True)
    if code in ('Delete','Home','PageUp','PageDown','MetaLeft','ControlLeft','AltLeft','AltRight','Fn'):
        label=k['label']
        return txt(label,13,46,{'Delete':78,'Home':70,'PgUp':65,'PgDn':65,'Win':47,'Control':92,'Alt':35,'Fn':31}[label],22 if label.startswith('Pg') else 18,c,True)
    if code.startswith('Digit'):
        i=int(code[-1])
        a,b=k['label'].split()
        w,h,y=((7,26,10),(5,26,10),(27,26,10),(25,22,11),(19,25,10),(24,24,10),(24,13,16),(21,24,10),(22,19,13),(7,26,10))[i]
        top=txt(a,16,y,w,h,c,i in (1,2,3))
        if i==8:top=g(''.join(g(l('M-10 0H10',c,3.3),f'rotate({r})') for r in (0,60,120)),'translate(27 23)')
        if i==6:top=l('M16 27L28 16 40 27',c,3.4)
        bot=txt(b,16,64,18,25,c,i in (2,3))
        if i==1:bot=l('M16 68L20 64V87',c,4.6)
        if i==6:bot=l('M24 64L17 76A8.3 8.3 0 1 0 20 73',c,3.5)
        return top+bot
    if code=='Backquote':return l('M15 23Q21 17 29 23T43 23M15 73L19 81',c,3.6)
    if code=='Minus':return l('M16 23H43M16 79H31',c,3.5)
    if code=='Equal':return l('M16 23H35M25.5 14V32M16 73H34M16 82H34',c,3.5)
    if code.startswith('Bracket'):
        a,b=k['label'].split()
        return txt(a,16,8,9,34,c)+txt(b,16,62,8,35,c)
    if code=='Backslash':return l('M16 10V38M16 64L33 93',c,4.5)
    if code=='Semicolon':return circle(19,16,3,c)+circle(19,31,3,c)+circle(19,68,3,c)+txt(',',16,80,6,11,c,True)
    if code=='Quote':return l('M16 18V27M28 18V27M22 73V82',c,3.6)
    if code=='Comma':return l('M36 16L16 27 36 38',c,3.4)+txt(',',16,79,6,11,c,True)
    if code=='Period':return l('M16 16L36 27 16 38',c,3.4)+circle(19,84,3,c)
    if code=='Slash':return txt('?',16,10,19,28,c)+l('M16 88L33 65',c,3.4)
    raise KeyError(code)

def save(filename,obj):
    (root/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    base=root.parent/'EVO75-Basalt'
    kit=json.loads((base/'kit.json').read_text('utf-8-sig'))
    kit.update(id='evo75s-stargrey',name='EVO75S 阳极星空灰原配',artworkCredit='Ticktype EVO75S, Star Grey. Reconstructed outlines from the JD star.jpg hero, including top row and custom logo keys.',palette=palette)
    (root/'2d/art').mkdir(exist_ok=True,parents=True)
    (root/'3d/model').mkdir(exist_ok=True,parents=True)
    (root/'3d/review').mkdir(exist_ok=True,parents=True)
    for k in kit['keys']:
        code=k['id']
        k['color']=accents.get(code,'graphite' if code in dark else 'snow')
        k['label']={'Escape':'Tt','Enter':'Ticktype','MetaLeft':'Win'}.get(code,k['label'])
        body=art(k,'#222327' if k['color']=='snow' else '#FFFFFF')
        if body:
            W=100+(k['w']-1)*151.19
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.3f} 115" width="{W:.3f}" height="115">{body}</svg>\n'
            k['art']='art/'+code+'.svg'
            (root/kit['artRoot']/k['art']).write_text(svg,encoding='utf-8')
        else:k['art']=None
    assert sum(bool(k['art']) for k in kit['keys'])==len(kit['keys'])-1
    print(kit['name'],len(kit['keys']),Counter(k['color'] for k in kit['keys']))
    save('kit.json',kit)
    mat=json.loads((base/'3d/finish.json').read_text('utf-8-sig'))
    mat.update(name='EVO75S Star Grey stock satin keycaps',scope='Visual approximation under studio lighting. Material and albedo are estimated, not instrument readings.')
    save('3d/finish.json',mat)
