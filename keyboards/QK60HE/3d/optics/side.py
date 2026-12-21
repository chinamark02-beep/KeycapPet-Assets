"""06-SIDE intersections in native image pixels, with the junctions shared by part pairs.
The paired view 05, and callouts 07–14/20 resolve obscured edges. No CAD template."""
from tools_d import *
import screws
import shoulder as rear
from edgecut import cap,trim,chamfer,conical,rim
def y(u):return (u-142)*120.9/(5994-142)-60.45
def z(v):return 1.15+(1965-v)*(31-1.15)/(1965-452)
def pt(u,v,r=0):return (y(u),z(v),r)
def high(u,r=0):return y(u),land(y(u)),r
def shoulder(u,r=0):return y(u),land(y(u))+1.95,r
def roof(q):
 # shared front bevel intersects the straight rail at the tangent indicated on 10-RF
 return land(q)+min(0,(q+55.0)*.407)
def rect(u,v,w,h,r):
 return [(u,v,r),(w,v,r),(w,h,r),(u,h,r)]
def parts():
 out=[]
 def side(name,color,solid):both(out,'Side_'+name,color,solid)
 def plane(a,b,p):return slab(0,a,b,p)
 def wall(a,p):return plane(144.1,a,p)
 # Footprint from 01-top, 09-LF and 10-RF. The wide toe tapers into a narrower rail.
 toe=slab(2,-1,40,[(140,-60.85),(144.43,-60.71,1.29),(148.95,-57.35,2.52),
 (148.95,-53.75,.65),(146.68,-44,1.5),(146.68,-11),(140,-11)])
 frontProfile=[(-60.45,1.15,1.66),(-60.45,roof(-60.45),1.53),(-55,land(-55),.24),
  high(556,.039),pt(1242,1745,1.85),pt(1386,1745,.22),pt(1454,1965,.25)]
 lug=wall(149.24,frontProfile)
 hole=[pt(498,1262,1.12),pt(1042,1758,1.65),pt(539,1758,1.44)]
 lug=remove(lug,plane(143,151,hole))
 lug=common(lug,toe)
 lug=chamfer(lug,.255,lambda x,y,z:x>146.6 and abs(z-5.234)<.03 and -53<y<-42)
 lug=cap(lug,[(148.95,-61),(148.95,-53.75),(146.68,-44),(146.68,-20)],land,.36)
 for i,(u,v) in enumerate([(348,1405),(384,1798)]):
  h,k=y(u),z(v)
  lug=remove(lug,cylinder(0,h,k,143.6,151,1.16))
  lug=remove(lug,cylinder(0,h,k,145.52,151,2.09))
  lug=conical(lug,148.95,h,k,2.09,.205)
  head,insert=screws.head(h,k)
  side('bolt'+str(i),'silver',head)
  side('hex'+str(i),'steel',insert)
 # Continue the bevel down the pitched nose and break the vertical parting edge.
 lug=cap(lug,[(144.78,-60.45),(148.95,-57.35),(148.95,-52)],lambda v:land(v)+(v+55)*.407,.36)
 lug=remove(lug,slab(2,-1,28,[(143,-61),(144.83,-61),(143,-59.17)]))
 lug=trim(lug,148.95,1.15,.21,False)
 def join(body):
  # Keep the bearing intact below two tiny complementary breaks on the joint.
  d=.065
  w=wire(0,144.1,[(-60.45+d,11),(-60.45+d,roof(-60.45)-d,1.53),
      (-55+d,land(-55)-d,.24),(-48,land(-48-d)-d),(-48,24),(-61,24),(-61,11)])
  return remove(body,BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w).Face(),gp_Vec(.13,-.13,.13)).Shape())
 side('clevis','shell',join(lug))
 # Large rear through-window. The shallow vertical inset is a blind pocket.
 back=[high(4285,.089),high(4376,1.27),shoulder(4464,1.58),(57.15,30.918,.235),
  (rear.crown_y,30.1,.5),(rear.back_y(z(1685)),z(1685),.18),pt(5050,1685,.34),
  pt(5102,1212,1.65),pt(4215,953,.12)]
 hood=wall(148.95,back)
 sight=[pt(4530,746,1.10),pt(5143,675,1.20),pt(5112,1076,1.16),pt(4480,913,1.15)]
 hood=remove(hood,plane(143.8,150,sight))
 # Shallow milled pocket, with a continuous land before the tangent break.
 z0=10.48
 z1=24.55+(rear.reveal(25.32)-45.42)*pitch
 recess=[(45.42,24.55,.97),(rear.reveal(z1),z1,1.16),
         (rear.reveal(z0),z0,1.04),(44.16,z0,1.01)]
 hood=remove(hood,plane(147.61,150,recess))
 rearPlan=rear.post_profile()
 hood=rim(hood,sight,148.95,.60)
 hood=rim(hood,recess,148.95,rear.lip)
 hood=common(hood,rearPlan)
 hood=rear.crest(hood,.34)
 side('hood','shell',hood)
 # Rear lower tray. Deliberate step below the latch is separate from its shadow.
 tray=wall(148.95,[pt(3935,1965,.28),pt(4062,1583,.51),pt(4350,1552,.57),
  pt(4374,1720,.86),(rear.back_y(z(1720)),z(1720),.15),(60.45,5.84,.07),(60.45,2.58,.2),(58.995,1.15,.26)])
 tray=common(tray,rearPlan)
 tray=trim(tray,148.95,1.15,.19,False)
 # Keep the original 1:1 ramp. Only the end of the cutter must clear
 # the high point, otherwise it leaves a projecting skin above the ramp.
 tray=trim(tray,148.95,z(1720),.22,reach=z(1552)-z(1720)+.50)
 side('heel','shell',tray)
 # Back the entire seam. A constant setback also follows the diagonal end in plan.
 seal=plane(144.11,148.57,[(41.35,z(1720)),(60.4,z(1720)),(60.4,z(1685)),(41.35,z(1685))])
 pocket=rear.post_profile(.38)
 side('heel_gasket','shell',common(seal,pocket))
 # actual machined serrations interrupt the top and bottom flats
 lever=plane(144.16,148.95,[pt(4598,1084,.37),pt(5076,1223,1.6),pt(5027,1683,1.34),pt(4401,1683,.64)])
 lever=fil(lever,.32)
 for i in range(10):
  a=4518+i*33.3
  lever=remove(lever,plane(148.708,149.8,[pt(a-17,1710),pt(a+174,1075),pt(a+186,1075),pt(a-5,1710)]))
  # Cut triangular flanks. Each land stays flat along the length of the rib.
  u,v,_=pt(a-17,1710)
  v2=z(1075)
  p=wire(2,v,[(148.81,u+.07),(149.15,u-.27),(149.15,u+.52),(148.81,u+.18)])
  lever=remove(lever,BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p).Face(),gp_Vec(0,y(a+174)-u,v2-v)).Shape())
 side('release','insert',lever)
 # Horizontal members. The lower web is set back behind the external bottom rail.
 railp=[pt(1390,1745),pt(1420,1720,.29),pt(3990,1720,.54),pt(3910,1965,.45),pt(1459,1965)]
 base=wall(146.68,railp)
 a,b=y(3825),z(1842)
 base=remove(base,cylinder(0,a,b,144.93,147.6,2.04))
 base=conical(base,146.68,a,b,2.04,.144)
 base=trim(base,146.68,1.15,.17,False)
 base=trim(base,146.68,z(1720),.34)
 side('bottom','shell',base)
 head,insert=screws.head(a,b,small=True)
 side('fastener','silver',head)
 side('socket','steel',insert)
 # The upper surface is also the common corner datum on both ends.
 # F. The oblique edge and its re-cut bevel follow the three-fastener registration.
 upper=[high(556,.039),high(4285,.08),pt(4215,953,.08),pt(4035,970,1.17),
  pt(3962,1013,1.32),pt(2510,1156,.92),pt(3096,1524,.64),
  pt(3525,1478,3.7),pt(3928,1715,.3),pt(1220,1715,.09),
  pt(2485,1600,1.00),pt(1775,1237,1.34),pt(1320,1274,1.35),
  pt(1234,1223,1.42),pt(831,1266,.86),pt(810,1330.758593,.13)]
 top=wall(147.61,upper)
 plan=slab(2,-2,45,[(143,-57),(147.56,-57),(147.56,-51.84,.21),(146.68,-48.2,.84),(146.68,17.28,.42),(147.53,18.32,.5),(147.53,31),(143,31)])
 top=common(top,plan)
 # The through cuts are made before stepping the exposed skin.
 top=cap(top,[(147.56,-57),(147.56,-51.84),(146.68,-48.2),(146.68,17.28),(147.53,18.32),(147.53,31)],land,.36)
 # The following two rim cuts resolve the upper arris, including the jogs.
 top=rim(top,[pt(2485,1600,1.00),pt(1775,1237,1.34),pt(1320,1274,1.35),pt(1234,1223,1.42),
    pt(831,1266,.86),pt(810,1330.758593,.13),(-38.179,6.083)],146.68,.205)
 top=rim(top,[(16.85,19.78,.08),pt(2510,1156,.92),pt(3096,1524,.64),pt(3525,1478,3.7),(16.85,6.6)],146.68,.185)
 # 05/06 tangent lines and the detached side frame in mungi-09. Stop the
 # central web below the continuous upper lip. The lower wedge is raised
 # against that web, with a further step out to the bottom rail. A single
 # machined solid; each return has a real root and a short bevel.
 def profcut(s,start,end,points):
  p=wire(1,start,[(x,land(start)-h,*r) for x,h,*r in points])
  tool=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p).Face(),gp_Vec(0,end-start,pitch*(end-start))).Shape()
  return remove(s,tool)
 top=profcut(top,-42,22,[(149,6.50),(146.10,6.50),(146.10,13.72,.06),
   (146.19,13.72,.022),(146.44,13.97,.035),(146.44,24),(149,24)])
 top=profcut(top,-36.6,16.98,[(149,4.75),(146.78,4.75),(146.27,5.26,.035),
   (146.10,5.26,.065),(146.10,7.08),(149,7.08)])
 # Narrow chamfers return down both sloping edges, on the recessed face.
 window=plane(143,150,[(-32,land(-32)-5.32),(-32,land(-32)-13.69),(5,land(5)-13.69),(5,land(5)-5.32)])
 top=rim(top,[pt(2485,1600,1.00),pt(1775,1237,1.34),pt(1320,1274,1.35),pt(1234,1223,1.42),
    pt(831,1266,.86),pt(810,1330.758593,.13),(-38.179,6.083)],146.10,.17,window)
 top=rim(top,[(16.85,19.78,.08),pt(2510,1156,.92),pt(3096,1524,.64),pt(3525,1478,3.7),(16.85,6.6)],146.10,.17,window)
 side('lintel','shell',join(top))
 return out
if __name__=='__main__':
 for n,m,g in parts()[::2]:print(n,len(list(pieces(g))),BRepCheck_Analyzer(g).IsValid())
