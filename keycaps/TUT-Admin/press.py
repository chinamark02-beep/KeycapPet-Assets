"""Shared drawing geometry for TUTKEYS Admin and Section 6."""
import ctypes as C
from ctypes import byref, c_void_p as ptr, c_float, c_int
from functools import lru_cache
import json

class Init(C.Structure):
    _fields_ = [('ver',c_int),('cb',ptr),('thread',c_int),('codec',c_int)]
api = C.WinDLL('gdiplus')
token = ptr()
if api.GdiplusStartup(byref(token),byref(Init(1)),None):
    raise RuntimeError('GDI+ could not be initialized')

@lru_cache(None)
def glyph(s,font,bold):
    # GDI+ returns the cubic outlines of the shaped string, including counters.
    f=ptr()
    if api.GdipCreateFontFamilyFromName(font,None,byref(f)):
        raise ValueError('Font unavailable '+font)
    path=ptr()
    api.GdipCreatePath(0,byref(path))
    rect=(c_float*4)()
    err=api.GdipAddPathString(path,s,len(s),f,int(bold),c_float(100),rect,None)
    api.GdipDeleteFontFamily(f)
    if err: raise ValueError((s,font,err))
    n=c_int()
    api.GdipGetPointCount(path,byref(n))
    pts=(c_float*(2*n.value))()
    ty=(C.c_byte*n.value)()
    api.GdipGetPathPoints(path,pts,n)
    api.GdipGetPathTypes(path,ty,n)
    api.GdipDeletePath(path)
    left,top=min(pts[::2]),min(pts[1::2])
    a,b=max(pts[::2])-left,max(pts[1::2])-top
    pieces=[]
    j=0
    for i,t in enumerate(ty):
        op=t&7
        c='M' if op==0 else 'L' if op==1 else 'C' if j==0 else ' '
        j=(j+1)%3 if op==3 else 0
        pieces.append(f'{c}{pts[i*2]-left:.2f} {pts[i*2+1]-top:.2f}'+('Z' if t&128 else ''))
    return ''.join(pieces),a,b

def g(body,m):
    return f'<g transform="{m}">{body}</g>'

def p(d,c):
    return f'<path d="{d}" fill="{c}" fill-rule="evenodd"/>'

def txt(s,x,y,h,c,w=0,b=False,center=False):
    face='Microsoft YaHei' if any(ord(z)>1023 for z in s) else 'Arial'
    d,a,r=glyph(s,face,b)
    fac=h/r
    sx=min(fac,w/a) if w else fac
    if center:x-=a*sx/2
    return g(p(d,c),f'translate({x:.2f} {y:.2f}) scale({sx:.6f} {fac:.6f})')

def l(d,c,width=3):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'

def circle(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'

def box(x,y,w,h,c,rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}"/>'

def arrow(x,y,d,c,kind='shaft'):
    body = p('M-23 -4 H3 V-12 L25 0 3 12 V4 H-23Z' if kind=='shaft' else 'M-18 -15 L18 0 -18 15 -12 0Z',c)
    return g(body,f'translate({x} {y}) rotate({dict(Up=-90,Down=90,Left=180,Right=0)[d]})')

class Kit:
    def __init__(self,folder,id_,name,palette,credit):
        self.folder=folder
        self.keys=[]
        self.art=folder/'2d/art'
        self.art.mkdir(exist_ok=True,parents=True)
        self.doc=dict(id=id_,name=name,artworkCredit=credit,artRoot='2d',palette=palette,keys=self.keys)
        self.ids=set()

    def add(self,code,row,x,y,col,draw=None,w=1,h=1,shape='standard',sec='base',label=None):
        assert code not in self.ids and col in self.doc['palette'],code
        self.ids.add(code)
        W=100+(w-1)*151.19
        H=115+(h-1)*151.19
        body=draw(W,H) if callable(draw) else draw
        img=None
        if body:
            s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.3f} {H:.3f}" width="{W:.3f}" height="{H:.3f}">{body}</svg>\n'
            (self.art/(code+'.svg')).write_text(s,encoding='utf8')
            img=f'art/{code}.svg'
        self.keys.append(dict(id=code,row=row,w=w,h=h,x=round(x,3),y=round(y,3),section=sec,color=col,art=img,shape=shape,label=label or code))
        return x+w

    def finish(self):
        from collections import Counter
        for i,k in enumerate(self.keys):
            for b in self.keys[:i]:
                for a,t in [('x','w'),('y','h')]:
                    if k[a]+k[t]<=b[a]+1e-4 or b[a]+b[t]<=k[a]+1e-4:break
                else: raise ValueError((k['id'],b['id']))
        (self.folder/'kit.json').write_text(json.dumps(self.doc,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(self.doc['name'],len(self.keys),Counter(k['section'] for k in self.keys),sum(bool(k['art']) for k in self.keys))

pairs=[('Backquote','~','\x60')]+[('Digit'+t,s,t) for t,s in zip('1234567890','!@#$%^&*()')]+[('Minus','_','-'),('Equal','+','=')]
letters=[('QWERTYUIOP',1.5),('ASDFGHJKL',1.75),('ZXCVBNM',2.25)]
nav=['Insert','Home','PageUp','Delete','End','PageDown']
pad=['NumLock','NumpadDivide','NumpadMultiply','NumpadSubtract']
arrows=[('Up',1,0),('Left',0,1),('Down',1,1),('Right',2,1)]
tsangan=[(0,1.5),(1,1),(2,1.5),(3,7),(4,1.5),(5,1),(7,1.5)]
