"""Physical kit coordinates in U. Vector artwork uses a 100-wide single-key top."""
from pathlib import Path
import json

FONT=json.loads((Path(__file__).resolve().parents[1]/'Kick75-nSA/2d/glyphs.json').read_text('utf8'))
UNIT=19.05*100/12.6
H=100*14.5/12.6

def group(body,x=0,y=0,scale=1,angle=0):
    return f'<g transform="translate({x:g} {y:g}) rotate({angle:g}) scale({scale:g})">{body}</g>'

def line(d,c,width=3):
    return f'<path d="{d}" stroke="{c}" fill="none" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'

def fill(d,c):
    return f'<path d="{d}" fill="{c}"/>'

def circle(x,y,r,c,width=0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c if not width else "none"}" stroke="{c}" stroke-width="{width}"/>'

def text(s,x,y,px,c,limit=300,squash=.71,weight=0,align=0):
    if not s:return ''
    body=''
    dx=0
    for ch in s:
        advance, path=FONT[ch]
        if path:
            body+=f'<path transform="translate({dx:.2f} 0)" d="{path}"/>'
        dx+=advance+1
    sy=px/100
    sx=min(sy*squash,limit/dx)
    return (f'<g transform="translate({x-align*dx*sx:.4f} {y:g}) scale({sx:.5f} {sy:.5f})" '
            f'fill="{c}" stroke="{c}" stroke-width="{weight}" stroke-linejoin="round">{body}</g>')

def arrow(turn,c):
    return group(line('M-18 0H11',c,3)+fill('M2 -8L21 0L2 8L7 0Z',c),29,31,1,turn)

def sign(s,c):
    if s=='*':return line('M14 51L29 66M29 51L14 66',c,4)
    if s=='/':return line('M9 58H33',c,4)+circle(21,49,2.8,c)+circle(21,67,2.8,c)
    return line('M10 56H32',c,4)

class Plate:
    def __init__(self,path,ident,name,colors,art,source):
        self.path=path
        self.ident=ident
        self.name=name
        self.colors=colors
        self.items=[]
        self.source=source
        self.art=art
        (self.path/'2d/art').mkdir(parents=True,exist_ok=True)

    def cap(self,code,r,x,y,col,label='',w=1,h=1,shape='standard',section='base',motif=None):
        assert not any(k['id']==code for k in self.items)
        assert col in self.colors
        if shape=='iso':
            assert w==1.5 and h==2 and r==3
        width=100+(w-1)*UNIT
        height=H+(h-1)*UNIT
        body=self.art(code,col,label,width,height,motif,shape)
        art=None
        if body:
            art='art/'+code+'.svg'
            svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.3f}" height="{height:.3f}" '
                 f'viewBox="0 0 {width:.3f} {height:.3f}">{body}</svg>\n')
            (self.path/'2d'/art).write_text(svg,encoding='utf8')
        source=self.source(code)
        self.items.append(dict(id=code,section=section,row=r,w=w,h=h,x=x,y=y,color=col,
                               shape=shape,art=art,label=label or code,source=source))
        return x+w

    def save(self):
        data=dict(id=self.ident,name=self.name,artworkCredit='TUTKEYS · vector interpretation of the supplied kit plates.',
                  palette=self.colors,artRoot='2d',keys=self.items)
        (self.path/'kit.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(self.ident,len(self.items),sum(bool(c['art']) for c in self.items),'printed')

    def rows(self,palette,legend,space,arrow_col,*,y=1.4):
        add=self.cap
        def key(code,row,x,dy,label,w=1,shape='standard'):
            return add(code,row,x,y+dy,palette(code),legend.get(code,label),w,shape=shape)
        add('Escape',4,0,0,palette('Escape'),legend.get('Escape','ESC'))
        for n in range(1,13):
            name='F'+str(n)
            add(name,4,n+1+.5*((n-1)//4),0,palette(name),name)
        for i,(code,s) in enumerate(zip(['PrintScreen','ScrollLock','Pause'],['Print','Scroll','Pause'])):
            add(code,4,15.5+i,0,palette(code),s)
        for i,(code,up,low) in enumerate(zip(['Backquote']+['Digit'+s for s in '1234567890']+['Minus','Equal'],
                                              '~!@#$%^&*()_+',chr(96)+'1234567890-=')):
            key(code,4,i,0,up+' '+low)
        key('Backspace',4,13,0,'Backspace',2)
        for i,(name,s) in enumerate(zip(['Insert','Home','PageUp','Delete','End','PageDown'],
                                        ['Insert','Home','PgUp','Delete','End','PgDn'])):
            key(name,4-i//3,15.5+i%3,i//3,s)
        for row,dy,left,width,label,alpha,right in [
            (3,1,'Tab',1.5,'Tab','QWERTYUIOP',[('BracketLeft','{ [',1),('BracketRight','} ]',1),('Backslash','| \\',1.5)]),
            (2,2,'CapsLock',1.75,'Caps Lock','ASDFGHJKL',[('Semicolon',': ;',1),('Quote','" '+"'",1),('Enter','Enter',2.25)]),
            (1,3,'ShiftLeft',2.25,'Shift','ZXCVBNM',[('Comma','< ,',1),('Period','> .',1),('Slash','? /',1),('ShiftRight','Shift',2.75)])]:
            x=key(left,row,0,dy,label,width)
            for c in alpha:
                x=key('Key'+c,row,x,dy,c,1,'homing' if c in 'FJ' else 'standard')
            for code,s,sz in right:
                x=key(code,row,x,dy,s,sz)
            assert x==15
        x=0
        for code,s in zip(['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','Fn','ControlRight'],
                          ['Control','Super','Alt','','Alt','Super','Fn','Control']):
            x=key(code,1,x,4,s,6.25 if not s else 1.25,'standard' if s else 'space')
        for v,dx,dy in [('Up',1,3),('Left',0,4),('Down',1,4),('Right',2,4)]:
            add('Arrow'+v,1,15.5+dx,y+dy,arrow_col,v,motif='arrow')

    def pad(self,base,operator,*,x=19,y=1.4):
        def add(code,r,i,j,col,s,w=1,h=1,shape='standard'):
            self.cap(code,r,x+i,y+j,col,s,w,h,shape,section='pad')
        for j,(name,s) in enumerate(zip(['NumLock','NumpadDivide','NumpadMultiply','NumpadSubtract'],['Num','/','*','-'])):
            add(name,4,j,0,operator,s)
        for n in range(1,10):
            i,j=(n-1)%3,(n-1)//3
            add('Numpad'+str(n),1+j,i,3-j,base(str(n)),str(n),shape='homing' if n==5 else 'standard')
        add('NumpadAdd',3,3,1,base('+'),'+',1,2)
        add('NumpadEnter',1,3,3,base('Enter'),'Enter',1,2)
        add('Numpad0',1,0,4,base('0'),'0',2)
        add('NumpadDecimal',1,2,4,base('.'),'.')

    def tsangan(self,col,space,y):
        x=0
        for code,text,w in zip(['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','ControlRight'],
                                ['Control','Super','Alt','','Alt','Super','Control'],[1.5,1,1.5,7,1.5,1,1.5]):
            x=self.cap(code+'Tsangan',1,x,y,col if text else space,text,w,shape='standard' if text else 'space',
                       section='compat' if text else 'space')
        for index,w in enumerate([2.25,2.75]):
            self.cap('SplitSpace'+str(index+1),1,4+index*2.25,y+1,space,'',w,shape='space',section='space')
