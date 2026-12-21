"""QK60 HE E lower assembly.  All shape traces originate in 02, 15-18 and 22.
Coordinates in mm, rear +Y, +Z up.  In the EXIF-normalised underside view
-X runs right and -Y down.  Run 'python floor.py trace' to re-vectorise.
"""
from math import radians,cos,sin,hypot,sqrt,acos,tan
import hashlib, json,sys
from pathlib import Path
from OCP.gp import gp_Pnt,gp_Vec
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire,
                                BRepBuilderAPI_MakeFace)
from OCP.GC import GC_MakeArcOfCircle
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet, BRepFilletAPI_MakeChamfer
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_EDGE,TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_ListOfShape
from OCP.BRepAdaptor import BRepAdaptor_Curve

HERE=Path(__file__).resolve().parent
OUTLINE=HERE/'floor_trace.json'
DX,DY=297.9/2085,120.9/838
def xy(col,row):
    return (1046-col)*DX,(453-row)*DY

def trace():
    import numpy as np,cv2
    from PIL import Image,ImageOps
    library=HERE.parents[5]/'QK60HE-Linebook'/'lines'
    ref=[next(library.glob(f'{k:02d}-*.jpg')) for k in (2,15,16,17,18,22)]
    a=np.asarray(ImageOps.exif_transpose(Image.open(ref[0])).convert('L'))
    u,v=a.shape[1]/2100,a.shape[0]/900
    x0,x1,y0,y1=round(630*u),round(1430*u),round(305*v),round(475*v)
    roi=a[y0:y1,x0:x1]
    contours,_=cv2.findContours((roi<170).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    paths=[]
    for c in sorted(contours,key=lambda c:cv2.boundingRect(c)[0]):
        if cv2.contourArea(c)<4000: continue
        # Keep the outside lip of the opening, excluding second lines at depth.
        q=cv2.approxPolyDP(c,1.30,True).reshape(-1,2)
        paths.append([[round(t,5) for t in xy((x+x0)/u,(y+y0)/v)] for x,y in q])
    assert len(paths)==12
    out={'source':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in ref},
         'image_px':[a.shape[1],a.shape[0]],'exif':4,'reference_chart_px':[2100,900],
         'origin_px':[1046,453],'dimensions_mm':[297.9,120.9],
         'limits_px':[2085,838],'contours_mm':paths}
    OUTLINE.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    return out

def _wire(points,r=0,z=0,inset=0):
    # Inset the tangent lines *and* arcs by the bevel run. This keeps the
    # made chamfer's outside lip exactly on the 02/22 trace, even on glyphs.
    ring=[]
    if inset:
        area2=sum(points[i-1][0]*y-points[i-1][1]*x for i,(x,y) in enumerate(points))
        if abs(area2)<1e-8: raise ValueError('Zero area lip')

    for i,(x,y) in enumerate(points):
        radius=1.0 if r=="trace" else r if isinstance(r,(float,int)) else r[i]
        p=gp_Pnt(x,y,z)
        if radius<=0:
            if inset: raise ValueError('Inset needs a finite corner radius')
            ring.append((p,None,p))
            continue
        b=points[i-1]
        c=points[(i+1)%len(points)]
        L=hypot(b[0]-x,b[1]-y)
        R=hypot(c[0]-x,c[1]-y)
        u,v=(b[0]-x)/L,(b[1]-y)/L
        w,t=(c[0]-x)/R,(c[1]-y)/R
        half=acos(max(-1,min(1,u*w+v*t)))/2
        if r=="trace":
            # Tangent radii smooth tessellated ink, bounded deviation 0.045 mm.
            radius=.045/max(1e-6,1/sin(half)-1)
        cap=.902 if radius>=4.8 and isinstance(r,list) else .499
        dist=min(radius/tan(half),cap*L,cap*R)
        if inset:
            run=inset if (w*v-u*t)*area2>0 else -inset
            shift=run/(sin(half)*hypot(u+w,v+t))
            x+=(u+w)*shift
            y+=(v+t)*shift
            dist-=run/tan(half)
            if dist<=0: raise ValueError('Lip chamfer exceeds corner radius')
        h=dist*tan(half)*(1/sin(half)-1)/hypot(u+w,v+t)
        ring.append((gp_Pnt(x+u*dist,y+v*dist,z),gp_Pnt(x+(u+w)*h,y+(v+t)*h,z),
                     gp_Pnt(x+w*dist,y+t*dist,z)))
    wire=BRepBuilderAPI_MakeWire()
    for i,(p,m,q) in enumerate(ring):
        wire.Add(BRepBuilderAPI_MakeEdge(ring[i-1][-1],p).Edge())
        if m is not None:
            wire.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(p,m,q).Value()).Edge())
    return wire.Wire()

def poly(pts,a,b,r=0,inset=0):
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(_wire(pts,r,a,inset)).Face(),gp_Vec(0,0,b-a)).Shape()

def box(x,y,w,h,r,a,b):
    i,j=w/2,h/2
    return poly([(x-i,y-j),(x+i,y-j),(x+i,y+j),(x-i,y+j)],a,b,r)

def disk(x,y,r,a,b):
    from OCP.gp import gp_Ax2,gp_Dir
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,a),gp_Dir(0,0,1)),r,b-a).Shape()

def cut(body,*neg):
    tools=TopTools_ListOfShape()
    args=TopTools_ListOfShape()
    args.Append(body)
    for n in neg: tools.Append(n)
    job=BRepAlgoAPI_Cut()
    job.SetArguments(args)
    job.SetTools(tools)
    job.SetNonDestructive(True)
    job.Build()
    if not job.IsDone(): raise ValueError('floor subtraction failed')
    return job.Shape()

def roll(body,amount,z):
    op=BRepFilletAPI_MakeFillet(body)
    it=TopExp_Explorer(body,TopAbs_EDGE)
    while it.More():
        edge=TopoDS.Edge_s(it.Current())
        c=BRepAdaptor_Curve(edge)
        if all(abs(c.Value(t).Z()-z)<1e-5 for t in (c.FirstParameter(),c.LastParameter())):
            op.Add(amount,edge)
        it.Next()
    op.Build()
    if not op.IsDone(): raise ValueError('floor fillet failed')
    return op.Shape()

def bevel(body,run,z,keep=None,chains=None):
    """Symmetric 45-degree relief on selected horizontal lip contours.
    Work on the visible plane before cutting finer features, never the mating plane.
    """
    op=BRepFilletAPI_MakeChamfer(body)
    it=TopExp_Explorer(body,TopAbs_EDGE)
    while it.More():
        edge=TopoDS.Edge_s(it.Current())
        it.Next()
        if op.Contour(edge): continue
        c=BRepAdaptor_Curve(edge)
        s,e=c.FirstParameter(),c.LastParameter()
        pts=[c.Value(t) for t in (s,(s+e)/2,e)]
        if any(abs(p.Z()-z)>1e-5 for p in pts): continue
        if keep is not None and not keep(pts[1].X(),pts[1].Y()): continue
        op.Add(run,edge)
    count=op.NbContours()
    if not count or (chains is not None and count!=chains):
        raise ValueError(f'floor bevel z={z}, run={run}, expected {chains} contours, got {count}')
    op.Build()
    if not op.IsDone(): raise ValueError(f'floor bevel failed z={z}, run={run}')
    return op.Shape()

def badge():
    data=json.loads(OUTLINE.read_text(encoding='utf-8'))
    weight=bevel(box(0,8.55,205.78,30.89,3.65,1.15,2.68),.45,1.15,chains=1)
    # Widths are inferred from paired lines, not physical measurements.
    window_run=.26
    glyph_run=.075
    windows=[poly(shape,.1,3.1,.95,window_run) for shape in weight_windows()]
    # Four rounded windows and separately traced glyph apertures.
    weight=bevel(cut(weight,*windows),window_run,1.15,lambda x,y: 63<abs(x)<100 and -2<y<19,4)
    holes=[poly(p,.1,3.15,"trace",glyph_run) for p in data['contours_mm']]
    return bevel(cut(weight,*holes),glyph_run,1.15,
                 lambda x,y: abs(x)<56 and -.5<y<22,12)

def weight_windows():
    return [[xy(x,y) for x,y in shape] for shape in [
        [(352,346),(468,459),(352,459)],[(383,331),(594,331),(594,459),(517,459)],
        [(1492,330),(1570,330),(1702,458),(1492,458)],[(1619,329),(1734,329),(1734,442)]]]


def build():
    out=[]
    def add(name,mat,solid):
        it=TopExp_Explorer(solid,TopAbs_SOLID)
        if not it.More(): raise ValueError('Missing '+name)
        first=TopoDS.Solid_s(it.Current())
        it.Next()
        if it.More(): raise ValueError('Unexpected split of '+name)
        out.append(('floor_'+name,mat,first))
    # Interface to the main shell.  Solid starts exactly at the shoe shoulder.
    add('foundation','shell',box(0,0,288.2,118.60,.38,2.90,5.65))
    add('rear_edge','shell',bevel(box(0,58.1,288.20,2.40,.38,1.45,2.90),.22,1.45))
    add('front_edge','shell',bevel(box(0,-58.29,288.20,2.02,.34,1.53,2.90),.20,1.53))
    body=box(0,12.97,288.20,87.66,.36,1.15,2.90)
    fore=box(0,-44.135,288.20,26.03,.40,1.15,2.90)
    add('lettered_weight','rose',badge())
    add('specular_liner','mirror',box(0,8.55,206.20,31.38,4.10,2.68,2.90))

    def seat(x,y,w,h,r):return box(x,y,w,h,r,.4,3.2)
    body=cut(body,box(0,8.55,211.95,36.22,6.20,.35,1.66))
    cuts=[seat(0,8.55,206.40,31.54,4.16)]
    # Two shoulder pockets on each side meet the central raised surround.
    for hand,side in ((-1,'esc'),(1,'backspace')):
        setback=93.10 if hand==1 else 91.9
        def pocket(points,r):
            return poly([(hand*x,y) for x,y in points],.3,1.63,r)
        cuts.append(pocket([(setback,45.56),(141.55,45.56),(141.55,16.33),
                          (106.34,16.33),(106.34,27.03),(setback,27.03)],
                          [.23,4.15,.23,.23,6.51,.23]))
        cuts.append(pocket([(106.34,15.28),(141.55,15.28),(141.55,-27.57),
                          (99.63,-27.57),(99.63,-9.93),(106.34,-9.93)],
                          [.25,.25,4.10,.33,.25,5.15]))
        cuts.append(seat(135.40*hand,5.55,4.40,13.1,1.13))
        add('side_tab_'+side,'light',roll(box(135.40*hand,5.55,4.06,12.76,
                                               1.01,1.33,2.90),.44,1.33))
        # Short fluted bridge below each end of the weight.
        x=95.1*hand
        cuts.append(seat(x,-18.78,6.38,17.64,.86))
        fluted=bevel(box(x,-18.78,5.98,17.28,.76,1.25,2.9),.15,1.25)
        ribs=[box(x,-25.68+i*2.3,6.46,1.13,.17,.25,1.65) for i in range(7)]
        add('fluted_link_'+side,'rose',cut(fluted,*ribs))
        # Rear cross-rail and transverse dividing bead beside the shoulder.
        cuts.append(pocket([(setback,57.14),(144.48,57.14),(144.48,37.1),
                          (143.73,37.1),(143.73,48.43),(setback,48.43)],
                          [0,0,0,0,5.75,.23]))
    cuts.append(box(.73,42.15,177.30,30.32,.22,.3,1.68))
    # Five channels from the lower centre of the back band, normalized about X.
    for k in range(5):
        cuts.append(box(.73,31.19+k*1.80,176.92,1.26,.34,1.57,2.13))
    cuts.append(box(1.27,47.10,71.68,7.78,3.85,1.55,2.19))
    add('oval_patch','shell',bevel(box(1.27,47.10,69.50,5.95,2.93,1.74,2.19),.27,1.74))
    cuts.append(box(0,-18.75,176.74,17.64,.4,.3,1.64))
    cuts.append(box(.45,-23.58,147.32,8.44,[.3,.3,5.1,5.1],1.53,2.08))
    add('front_centre','shell',bevel(box(.45,-24.08,144.72,6.92,
                                         [.22,.22,4.25,4.25],1.41,2.08),.16,1.41))
    # Round rear insert with annular reveal, separate stop and split ring.
    cx,cy=-124.25,32.24
    cuts.append(disk(cx,cy,10.08,.4,3.55))
    ring=cut(bevel(disk(cx,cy,9.94,1.16,2.9),.40,1.16),disk(cx,cy,7.91,.3,3.5))
    notch=box(cx-6.63,cy,4.07,2.62,.82,.25,1.91)
    add('port_ring','steel',cut(bevel(ring,.145,1.16,lambda x,y: hypot(x-cx,y-cy)<8,1),notch))
    add('port_disc','silver',cut(bevel(disk(cx,cy,7.78,1.21,2.9),.23,1.21),notch))
    add('port_tab','rose',bevel(box(cx-6.63,cy,3.84,2.38,.76,1.18,1.91),.16,1.18))
    mouths=[]
    for sign in [-1,1]:
        for col in (42.46,137.30):
            x=col*sign
            y=-54.98
            name=('a' if sign<0 else 'b')+str(int(col))
            mouths.append(box(x,y-1.65,5.04,8.23,[.22,.22,2.51,2.51],.1,3.4))
            head=roll(disk(x,y,1.92,1.35,2.90),.19,1.35)
            cross=[]
            for k in range(12):
                a=radians(k*30+17)
                r=1.1 if k%2 else .64
                cross.append((x+r*cos(a),y+r*sin(a)))
            add('screw_'+name,'steel',cut(head,poly(cross,.1,2.42,.19)))
        for label,y in [('back',52.92),('front',-52.10)]:
            x=sign*118.65
            if label=='back':
                x=sign*119.60+.55
                y=52.88-sign*.38
            (cuts if label=='back' else mouths).append(seat(x,y,31.95,4.96,1.4))
            pad=roll(box(x,y,31.24,4.37,1.23,0,2.90),.31,0)
            grooves=[box(x+(k-5)*2.58,y,1.10,3.74,.49,-.33,.23) for k in range(11)]
            add('tread_'+label+('_left' if x<0 else '_right'),'rubber',cut(pad,*grooves))
    # Detail 18 resolves the blank plate on the left part of the underside.
    # Local reference x=73..405 y=266..400, mapped by the 31.95 mm pad.
    mouths.append(box(119.04,-40.35,42.88,17.26,1.04,.3,1.53))
    add('blank_recess','shell',bevel(box(119.04,-40.35,42.26,16.68,
                                         .84,1.26,1.53),.10,1.26))
    fore=cut(fore,*mouths)
    add('front_band','shell',bevel(fore,.18,1.15))
    body=cut(body,*cuts)
    # Local bottoms sit at three heights. Pick only the exposed lips.
    body=bevel(body,.155,1.63,
               lambda x,y: 103<abs(x)<137 and 49.5<y<56,2)
    body=bevel(body,.125,1.63,
               lambda x,y: 133<abs(x)<138 and -1.1<y<12.3,2)
    body=bevel(body,.14,1.63,
               lambda x,y: hypot(x-cx,y-cy)<10.15,1)
    body=bevel(body,.13,1.66,
               lambda x,y: abs(x)<103.3 and -7.4<y<24.5,1)
    body=bevel(body,.095,1.68,lambda x,y: -87<x<88 and 30<y<39.3,5)
    body=bevel(body,.20,1.68,lambda x,y: abs(x)<37.5 and 43<y<52,1)
    add('main_plate','shell',bevel(body,.16,1.15))
    return out

if __name__=='__main__':
    if 'trace' in sys.argv:trace()
    import time
    start=time.perf_counter()
    items=build()
    print(len(items),'solids in',round(time.perf_counter()-start,3),'s')
    for label,mat,s in items:
        if not BRepCheck_Analyzer(s).IsValid():raise ValueError(label)
    print('All valid')
