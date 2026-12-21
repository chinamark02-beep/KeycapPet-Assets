"""Explicit machined arrises. Millimetres. A failed or empty bevel is a build error."""
from tools_d import *
from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

def chamfer(body,d,*samples):
    op=BRepFilletAPI_MakeChamfer(body)
    for test in samples:
        edges=[]
        for obj in pieces(body,TopAbs_EDGE):
            e=TopoDS.Edge_s(obj); c=BRepAdaptor_Curve(e)
            a,b=c.FirstParameter(),c.LastParameter()
            p=np.array(c.Value(a).Coord());q=np.array(c.Value(b).Coord()); m=c.Value((a+b)/2).Coord()
            if test(*m):edges.append((np.linalg.norm(q-p),e))
        if not edges:raise ValueError(('no bevel seed',d))
        op.Add(d,max(edges,key=lambda u:u[0])[1])
    op.Build()
    if not op.IsDone():raise RuntimeError(('chamfer failed',d))
    return checked(body,op.Shape(),d)

def checked(body,after,d):
    def measure(s):
        prop=GProp_GProps();BRepGProp.VolumeProperties_s(s,prop);return prop.Mass()
    if len(list(pieces(after)))!=1 or not BRepCheck_Analyzer(after).IsValid() or measure(body)-measure(after)<1.e-6:
        raise RuntimeError(('invalid or empty cut',d))
    return after

def conical(body,at,y,z,r,d):
    cutter=BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(at-d,y,z),gp_Dir(1,0,0)),r,r+d+.25,d+.25).Shape()
    return checked(body,remove(body,cutter),d)

def trim(body,x,height,d,top=True,*,reach=3):
    # XZ section across the exposed long edge.
    k=-1 if top else 1
    t=slab(1,-66,66,[(x-d,height),(x+1,height+k*(d+1)),(x+1,height-reach*k),(x-d-reach,height-reach*k)])
    return checked(body,remove(body,t),d)

def rim(body,outline,x,width,limit=None):
    # An offset polygon with arc centres held fixed. The bore and bevel meet
    # between two loft sections, avoiding a coincident skin at the inner lip.
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    xy=np.array([p[:2] for p in outline]);e=np.roll(xy,-1,axis=0)-xy
    norm=e[:,[1,0]]*[1,-1]/np.linalg.norm(e,axis=1)[:,None]
    sign=np.sign((xy*norm*np.linalg.norm(e,axis=1)[:,None]).sum())
    norm*=sign
    def section(k):
        points=[]
        for i,p in enumerate(xy):
            r=outline[i][2] if len(outline[i])>2 else 0
            a,b=norm[i-1],norm[i]
            turn=np.sign(sign*(a[0]*b[1]-a[1]*b[0]))
            q=p+k*(a+b)/(1+np.dot(a,b))
            points.append((*q,max(.025,r+k*turn) if r else 0))
        return wire(0,x-width+k,points)
    s=BRepOffsetAPI_ThruSections(True,True,1e-7)
    s.AddWire(section(-.049));s.AddWire(section(width+.085));s.Build()
    if not s.IsDone():raise RuntimeError('window bevel tool')
    tool=s.Shape() if limit is None else common(s.Shape(),limit)
    return checked(body,remove(body,tool),width)

def cap(body,stations,upper,d):
    # A 1:1 chamfer traced in plan and swept from above the keybed. No constant-X shortcut at the jog.
    # X displacement equals distance normal to the sloped bed, not vertical drop.
    stretch=hypot(1,upper(1)-upper(0))
    crest=[(x-d-.15,y,upper(y)+.15*stretch) for x,y in stations]
    crest+=[(153,y,upper(y)+.15*stretch) for x,y in (stations[-1],stations[0])]
    wireframe=BRepBuilderAPI_MakeWire()
    for i,p in enumerate(crest):
        wireframe.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(*crest[i-1]),gp_Pnt(*p)).Edge())
    prism=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wireframe.Wire()).Face(),gp_Vec(2,0,-2*stretch)).Shape()
    return checked(body,remove(body,prism),d)
