"""06-SIDE intersections in native image pixels, with the junctions shared by part pairs.
The paired view 05, and callouts 07–14/20 resolve obscured edges. No CAD template."""
from tools_d import *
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
 frontProfile=[(-60.45,1.15,1.66),(-60.45,roof(-60.45),1.53),(-55,land(-55),2.9),
  high(556,.13),pt(1242,1745,1.85),pt(1386,1745,.22),pt(1454,1965,.25)]
 lug=wall(149.24,frontProfile)
 hole=[pt(498,1262,1.12),pt(1042,1758,1.65),pt(539,1758,1.44)]
 lug=remove(lug,plane(143,151,hole))
 # Round the window on the outside before trimming the shoulder.
 lug=fil(lug,.3,0,149.24)
 lug=common(lug,toe)
 for i,(u,v) in enumerate([(348,1405),(384,1798)]):
  h,k=y(u),z(v)
  lug=remove(lug,cylinder(0,h,k,143.6,151,1.16))
  lug=remove(lug,cylinder(0,h,k,145.52,151,2.09))
  head=fil(cylinder(0,h,k,145.54,146.73,1.77),.16)
  head=remove(head,cylinder(0,h,k,146.31,147.1,.864,6))
  side('bolt'+str(i),'silver',head)
  side('hex'+str(i),'steel',cylinder(0,h,k,146.31,146.335,.85,6))
 side('clevis','shell',fil(lug,.105))
 # Large rear through-window. The shallow vertical inset is a blind pocket.
 back=[high(4285,.089),high(4376,1.27),shoulder(4464,1.58),(57.15,30.918,.46),
  (58.85,30.1,.5),(60.45,13.5),(60.45,z(1685),.18),pt(5050,1685,.34),
  pt(5102,1212,1.65),pt(4215,953,.12)]
 hood=wall(148.95,back)
 hood=remove(hood,plane(143.8,150,[pt(4530,746,1.36),pt(5172,675,1.47),pt(5111,1117,1.48),pt(4443,932,1.28)]))
 hood=remove(hood,plane(147.61,150,[pt(5268,811,.98),pt(5620,778,1.23),pt(5684,1515,1.12),pt(5192,1515,1.12)]))
 # top curve with a diagonally closing outer wall. Keep one narrow land outside the reveal.
 rearPlan=slab(2,-1,40,[(140,14),(148.95,14),(148.95,54.53,1.8),(144.2,60.45,.58),(140,60.45)])
 hood=common(hood,rearPlan)
 hood=fil(hood,.23,0,148.95)
 side('hood','shell',fil(hood,.098))
 # Rear lower tray. Deliberate step below the latch is separate from its shadow.
 tray=wall(148.95,[pt(3935,1965,.28),pt(4062,1583,.51),pt(4350,1552,.57),
  pt(4374,1720,.86),(60.45,z(1720),.2),(60.45,z(1780),.5),(58.93,1.15,.68)])
 tray=common(tray,rearPlan)
 side('heel','shell',fil(tray,.15))
 side('heel_gasket','shell',fil(common(plane(144.11,147.75,[(41.95,z(1719)),(60.4,z(1719)),(60.4,z(1686)),(41.95,z(1686))]),rearPlan),.062))
 # actual machined serrations interrupt the top and bottom flats
 lever=plane(144.16,148.95,[pt(4598,1084,.37),pt(5076,1223,1.6),pt(5027,1683,1.34),pt(4401,1683,.64)])
 lever=fil(lever,.32)
 for i in range(10):
  a=4518+i*33.3
  lever=remove(lever,plane(148.708,149.8,[pt(a-17,1710),pt(a+174,1075),pt(a+186,1075),pt(a-5,1710)]))
 side('release','insert',fil(lever,.04,0,148.95))
 # Horizontal members. The lower web is set back behind the external bottom rail.
 railp=[pt(1390,1745),pt(1420,1720,.29),pt(3990,1720,.54),pt(3910,1965,.45),pt(1459,1965)]
 base=wall(146.68,railp)
 a,b=y(3825),z(1842)
 base=remove(base,cylinder(0,a,b,144.93,147.6,2.04))
 side('bottom','shell',fil(base,.12))
 side('fastener','silver',remove(fil(cylinder(0,a,b,144.99,146.37,1.659),.2),cylinder(0,a,b,145.95,147,.76,6)))
 side('socket','steel',cylinder(0,a,b,145.95,145.96,.75,6))
 # The upper surface is also the common corner datum on both ends.
 upper=[high(556,.125),high(4285,.08),pt(4215,953,.08),pt(4035,970,1.17),
  pt(3962,1013,1.32),pt(2510,1156,.92),pt(3096,1524,.64),
  pt(3525,1478,3.7),pt(3928,1715,.3),pt(1220,1715,.09),
  pt(2300,1600,1.43),pt(1751,1237,1.34),pt(1320,1274,1.35),
  pt(1234,1223,1.42),pt(831,1266,.86),pt(810,1330.758593,.13)]
 top=wall(147.61,upper)
 plan=slab(2,-2,45,[(143,-57),(147.56,-57),(147.56,-51.84,.21),(146.68,-48.2,.84),(146.68,17.28,.42),(147.53,18.32,.5),(147.53,31),(143,31)])
 top=common(top,plan)
 # Small jog in the cap, with a thinner, inward-facing return at the foot of the brace
 top=remove(top,plane(146.04,148.1,[(-44,3.5),(-44,5.83),(17,11.72),(22,12.2),(22,3.5)]))
 side('lintel','shell',fil(top,.113))
 return out
if __name__=='__main__':
 for n,m,g in parts()[::2]:print(n,len(list(pieces(g))),BRepCheck_Analyzer(g).IsValid())
