"""D, posterior beam. Coordinates: x rightward on the typing face, y rear, z up.
Drawings 01,04,06,07,08,11,12 and 19. Run this file with --trace for fresh vectors.
All depths normal to the 04 plane are inferred from oblique views 12/19.
"""
from pathlib import Path
from math import radians, cos, sin, tan, pi
import json
from OCP.gp import gp_Pnt as P, gp_Vec, gp_Dir, gp_Ax1, gp_Ax2, gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace as Face, BRepBuilderAPI_MakeWire as Wire, BRepBuilderAPI_MakeEdge as Edge, BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Common
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeCylinder
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.GC import GC_MakeArcOfCircle
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

path=Path(__file__).with_suffix('.json')
A=radians(5.5)
C,S=cos(A),sin(A)
def local(y,z):
    return ((y-58)*C+(z-31)*S, (z-31)*C-(y-58)*S)

def trace():
    import hashlib
    import cv2 as cv
    import numpy as np
    d=path.parents[6]/'QK60HE-Linebook'/'lines'
    source={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(d.glob('*.jpg')) if int(f.name[:2]) in [1,4,6,7,8,11,12,19]}
    im=cv.imread(str(d/'07-LB.jpg'),cv.IMREAD_GRAYSCALE)
    roi=im[675:1002,730:1760]
    contours,h=cv.findContours((roi<100).astype('uint8'),cv.RETR_TREE,cv.CHAIN_APPROX_SIMPLE)
    def children(parent):
        return sorted((i for i,c in enumerate(contours) if h[0,i,3]==parent and abs(cv.contourArea(c))>80), key=lambda i:cv.boundingRect(contours[i])[0])
    def vertices(i):
        return (cv.approxPolyDP(contours[i],2.1,True).reshape(-1,2)+np.array([730,675])).tolist()
    marks=[[vertices(i)]+[vertices(j) for c in children(i) for j in children(c)] for i in children(-1)]
    assert [len(m) for m in marks]==[2,1,2,3,2]
    # Intersections along thin runs on datum axes. Cuts 04 are measured on their outer contour.
    rear=cv.imread(str(d/'04-rear.jpg'),0)
    top=cv.imread(str(d/'01-top.jpg'),0)
    def pick(row,target,limit=4):
        p=np.where(row<105)[0]
        nearest=min((round(float(a.mean()),2) for a in np.split(p,np.where(np.diff(p)>1)[0]+1) if len(a)),key=lambda x:abs(x-target))
        if abs(nearest-target)>limit: raise ValueError((target,nearest))
        return nearest
    def at(row,targets):return [pick(row,t) for t in targets]
    data=dict(sha256=source, badge07=marks,
        x04=at(rear[1390,:],[135,280,4628,5186,5335,5661,5828,5974]),
        z04=at(rear[:,1120],[1034,1214,1244,1294,1309,1359,1374,1424,1439,1489,1513,1534]),
        x01=at(top[399,:],[447,472,1582,5077,5131,5186,5240,5294,5348]),
        y01=at(top[:,1270],[375,391,452,462,470,480,487,497,505,515,552]),
        screw04=[[388,4506],[1275,1456]],
        duct04=[502,4390],socket04=[5486,1413],ledge04=[1294,1502])
    path.write_text(json.dumps(data,indent=1),encoding='utf-8')

def collect(s,k):
    e=TopExp_Explorer(s,k)
    while e.More():
        yield e.Current()
        e.Next()

def one(s):
    solids=list(collect(s,TopAbs_SOLID))
    if len(solids)!=1:raise ValueError('rear: unexpected solids '+str(len(solids)))
    return TopoDS.Solid_s(solids[0])

def op(a,b,tool=BRepAlgoAPI_Cut):
    obj=tool(a,b)
    if not obj.IsDone(): raise ValueError('rear: boolean failure')
    return one(obj.Shape())

def soften(s,r):
    f=BRepFilletAPI_MakeFillet(s)
    for e in collect(s,TopAbs_EDGE):
        f.Add(r,TopoDS.Edge_s(e))
    f.Build()
    if not f.IsDone(): raise ValueError('rear: roundover failed')
    return one(f.Shape())

def polygon(points):
    w=Wire()
    for a,b in zip(points,points[1:]+points[:1]):
        w.Add(Edge(P(*a),P(*b)).Edge())
    return w.Wire()

def pull(w,vector):
    return BRepPrimAPI_MakePrism(Face(w).Face(),gp_Vec(*vector)).Shape()

def rounded(x,z,width,height,radius,station,plan=False):
    # Exact circular arcs, no spline approximation.
    r=min(radius,width*.5-.0005,height*.5-.0005)
    a,b=x-width/2,x+width/2
    c,d=z-height/2,z+height/2
    def p(i,j):return P(i,j,station) if plan else P(i,station,j)
    w=Wire()
    def line(a,b):w.Add(Edge(a,b).Edge())
    def arc(a,m,b):w.Add(Edge(GC_MakeArcOfCircle(a,m,b).Value()).Edge())
    k=r*(1-2**-.5)
    line(p(a+r,c),p(b-r,c));arc(p(b-r,c),p(b-k,c+k),p(b,c+r))
    line(p(b,c+r),p(b,d-r));arc(p(b,d-r),p(b-k,d-k),p(b-r,d))
    line(p(b-r,d),p(a+r,d));arc(p(a+r,d),p(a+k,d-k),p(a,d-r))
    line(p(a,d-r),p(a,c+r));arc(p(a,c+r),p(a+k,c+k),p(a+r,c))
    return w.Wire()

def recess(x,z,w,h,r,v0,v1):
    return pull(rounded(x,z,w,h,r,v0),(0,v1-v0,0))
def loft(wires):
    t=BRepOffsetAPI_ThruSections(True,True)
    for w in wires:t.AddWire(w)
    t.Build()
    return one(t.Shape())
def disk(x,z,r,v0,v1):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(P(x,v0,z),gp_Dir(0,1,0)),r,v1-v0).Shape()
def hexwell(x,z,r,v0,v1):
    return pull(polygon([(x+r*sin(i*pi/3),v0,z+r*cos(i*pi/3)) for i in range(6)]),(0,v1-v0,0))
def prismXY(points,w0,w1):
    return pull(polygon([(x,y,w0) for x,y in points]),(0,0,w1-w0))
def prismXZ(points,v0,v1):
    return pull(polygon([(x,v0,z) for x,z in points]),(0,v1-v0,0))
def prismYZ(points,x0,x1):
    return pull(polygon([(x0,y,z) for y,z in points]),(x1-x0,0,0))

def build():
    d=json.loads(path.read_text(encoding='utf-8'))
    items=[]
    pose=gp_Trsf()
    pose.SetRotation(gp_Ax1(P(0,0,0),gp_Dir(1,0,0)),A)
    pose.SetTranslationPart(gp_Vec(0,58,31))
    def put(name,mat,solid):
        items.append(('rear_'+name,mat,one(BRepBuilderAPI_Transform(solid,pose,False).Shape())))
    # Rear view reverses X. Elevations registered on the shoulder and lower moulding.
    u0,u1,u2,u3,u4,u5,u6,u7=d['x04']
    def X(pixel):return ((u0+u7)*.5-pixel)*297.9/(u7-u0)
    Zs=d['z04']
    def Z(pixel):return -(pixel-Zs[0])*25.10/((Zs[-1]-Zs[0])*C)
    xmin,xmax=X(u6),X(u1)
    a,b=X(u3),X(u2)
    bottom,top=Z(Zs[-2]),Z(Zs[1])
    mid,h=(top+bottom)*.5,top-bottom
    front=-.225
    shelf=-4.77
    upper=[(46.60,5.90),(60.45,5.90),(60.45,13.50),(58.85,30.10),(57.15,30.918),
        (46.60,31+(46.6-58)*tan(A))]
    body=prismYZ([local(y,z) for y,z in upper],-144.1,144.1)
    # Actual pocket on the rear, silhouette and square reveal along 04.
    body=op(body,recess((xmax+xmin)/2,mid,xmax-xmin,h,2.65,shelf,2))
    # Long inner shoulder broken by a small bevel and a second ledge.
    inner=prismYZ([(-15,-1.68),(-8.72,-1.68),(-6.4,0),(-6.4,2),(-15,2)],-77.85,146)
    # Rounded inside turn near backspace on sheet 08.
    inner=op(inner,pull(rounded(19,-12.15,246.32,11.9,1.43,-3,True),(0,0,6)),BRepAlgoAPI_Common)
    body=op(body,inner)
    # Three half-width channels chamfer at their outer ends.
    t0,t1,t2,*breaks=d['x01']
    def T(px):return (px-3059.5)*297.9/5420.5
    for k in range(3):
        x0,x1=map(T,breaks[2*k:2*k+2])
        cutter=prismXZ([(x0-.25,.70),(x0,0),(x0+.32,-.54),(x1-.32,-.54),(x1,0),(x1+.25,.7)],-7.38,.55)
        body=op(body,cutter)
    # 07 / 11 / 19 show a chamfered U-shaped rebate under a slanted tag.
    side_left=-143.49
    over_right=T(1654)
    def plan(offset):
        l,r=side_left-offset,over_right+offset
        rear=-1.285+offset
        fore=-10.57-offset
        return [(l,fore),(r,fore),(r,rear-2.19),(r-2.19,rear),(l+2.88,rear),(l,rear-2.88)]
    # Rounding *before* the end-face cut lets the x-y sweep continue on the bevel.
    # These radii differ between the two landings on 07 and are quite clear on 11.
    def flank_blank(offset,high):
        from OCP.BRepAdaptor import BRepAdaptor_Curve
        blank=prismXY(plan(offset),-3.10-(.05 if offset else 0),high)
        tool=BRepFilletAPI_MakeFillet(blank)
        for e in collect(blank,TopAbs_EDGE):
            edge=TopoDS.Edge_s(e)
            u=BRepAdaptor_Curve(edge)
            p=u.Value(u.FirstParameter())
            q=u.Value(u.LastParameter())
            if abs(p.Z()-q.Z())<3: continue
            fillet=(.24 if p.Y() < -8 else (2.08 if p.X() < -110 else 1.58))+offset
            tool.Add(fillet,edge)
        tool.Build()
        if not tool.IsDone():raise ArithmeticError('tag edge fillet')
        return one(tool.Shape())
    well=flank_blank(.145,4.5)
    body=op(body,well)
    # Expose the lower folded tab from the keyboard side of the part.
    body=op(body,prismXZ([(side_left+.07,-3.15),(over_right-.065,-3.15),(over_right-.065,.28),(side_left+.07,.28)],-13,-9.94))
    put('bridge','shell',body)
    # Lettered part. Flat deck, two oblique end faces, corner diagonals in plan,
    # perimeter edge return and a recessed step under the long overhang.
    crown=2.49
    left_crest=side_left+(t1-422.5)*297.9/5420.5
    right_crest=T(t2)
    tag=flank_blank(0,crown+1)
    cap=prismXZ([(side_left-1,-4.0),(over_right+1,-4.0),(over_right+1,-.46),
                 (right_crest,crown),(left_crest,crown),(side_left-1,-.55)],-14,2)
    tag=op(tag,cap,BRepAlgoAPI_Common)
    tag=soften(tag,.195)
    relief=prismXZ([(side_left+3.5,-3.5),(side_left+3.5,-1.58),(side_left+4.3,-.86),
              (over_right-2.35,-.86),(over_right-1.68,-1.58),(over_right-1.68,-3.5)],-12,-9.87)
    tag=op(tag,relief)
    y0,y1,*g=d['y01']
    def Y(px):return -1.285-(px-y1)*(10.57-1.285)/(g[-1]-y1)
    for k in range(4):
        lo,hi=Y(g[2*k+1]),Y(g[2*k])
        c1,c2=T(962),right_crest+.85
        cut=loft([rounded((c1+c2)/2,(lo+hi)/2,c2-c1-.21,hi-lo-.21,.07,crown-.3,True),
                  rounded((c1+c2)/2,(lo+hi)/2,c2-c1,hi-lo,.13,crown,True),
                  rounded((c1+c2)/2,(lo+hi)/2,c2-c1,hi-lo,.13,crown+.26,True)])
        tag=op(tag,cut)
    # Vectorized 07 logo is cut into the raised part. Inner contours island in place.
    for i,compound in enumerate(d['badge07']):
        def ring(points,z):
            return [((x-638)*.01941+left_crest, -1.28-(y-599)*.0196,z) for x,y in points]
        letter=prismXY([p[:2] for p in ring(compound[0],0)],crown-.31,crown+.24)
        for hole in compound[1:]:
            letter=op(letter,prismXY([p[:2] for p in ring(hole,0)],crown-.37,crown+.33))
        tag=op(tag,letter)
    put('nameplate','rose',tag)
    # Recessed heat-sink, fitted electronics cover and socket end cap.
    depth=shelf+.025
    def slab(xlo,xhi,rad,fy=front):
        return recess((xlo+xhi)/2,mid,xhi-xlo,h-.34,rad,depth,fy)
    # inner butt end near the blank cover has a tighter radius than its outer end
    grill=prismXZ([(b+.08,bottom+.17),(xmax-.17,bottom+.17),(xmax-.17,top-.17),(b+.08,top-.17)],depth,front)
    grill=op(grill,recess((xmax+xmin)/2,mid,xmax-xmin-.34,h-.34,2.48,depth-1,front+1),BRepAlgoAPI_Common)
    grill=soften(grill,.12)
    x1,x2=map(X,d['duct04'])
    for k in range(4):
        d0,d1=map(Z,Zs[2+2*k:4+2*k])
        w=x1-x2
        height=d0-d1
        channel=loft([rounded((x1+x2)/2,(d0+d1)/2,w-.62,height-.62,.945,front-.84),
                      rounded((x1+x2)/2,(d0+d1)/2,w-.56,height-.56,.975,front-.31),
                      rounded((x1+x2)/2,(d0+d1)/2,w,height,1.25,front),
                      rounded((x1+x2)/2,(d0+d1)/2,w,height,1.25,front+.30)])
        grill=op(grill,channel)
    for i,px in enumerate(d['screw04'][0]):
        for j,pz in enumerate(d['screw04'][1]):
            x,z=X(px),Z(pz)
            grill=op(grill,disk(x,z,2.23,front-1.31,front+.18))
            screw=soften(disk(x,z,1.945,front-1.31,front-.075),.26)
            screw=op(screw,hexwell(x,z,.846,front-.85,front+.2))
            put('hex_%d%d'%(i,j),'steel',screw)
    put('cooling_plate','shell',grill)
    lid=soften(slab(a+.075,b-.075,.20,front-.37),.08)
    put('cover','shell',lid)
    usbc=soften(slab(xmin+.17,a-.075,2.48),.105)
    x0=(X(u4)+X(u5))*.5
    z0=(Z(d['ledge04'][0])+Z(d['ledge04'][1]))*.5+.23
    width=X(u4)-X(u5)
    mouth=loft([rounded(x0,z0,width-.66,9.76,3.22,depth-.5),
               rounded(x0,z0,width-.66,9.76,3.22,front-.36),
               rounded(x0,z0,width,10.41,3.54,front),
               rounded(x0,z0,width,10.41,3.54,front+.3)])
    usbc=op(usbc,mouth)
    put('socket_bezel','shell',usbc)
    x,z=X(d['socket04'][0]),Z(d['socket04'][1])
    bezel=soften(recess(x,z,9.185,3.48,1.60,shelf,shelf+.60),.093)
    bezel=op(bezel,recess(x,z,8.64,2.91,1.32,shelf-.3,shelf+.83))
    put('type_c_shell','silver',bezel)
    put('type_c_shadow','dark',recess(x,z,8.58,2.85,1.3,shelf,shelf+.18))
    tongue=soften(recess(x,z,6.70,.755,.27,shelf+.18,shelf+.43),.072)
    put('type_c_tongue','steel',tongue)
    return items

if __name__=='__main__':
    import sys,time
    if '--trace' in sys.argv:trace()
    start=time.time()
    parts=build()
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.BRepBndLib import BRepBndLib
    from OCP.Bnd import Bnd_Box
    for i,(name,_,s) in enumerate(parts):
        box=Bnd_Box()
        BRepBndLib.AddOptimal_s(s,box,False,False)
        assert BRepCheck_Analyzer(s).IsValid(),name
        print(name,[round(p,4) for p in box.Get()])
        for other,__,t in parts[:i]:
            g=GProp_GProps()
            BRepGProp.VolumeProperties_s(BRepAlgoAPI_Common(s,t).Shape(),g)
            if abs(g.Mass())>1e-7:raise AssertionError((name,other,g.Mass()))
    print('Test duration',round(time.time()-start,2))
