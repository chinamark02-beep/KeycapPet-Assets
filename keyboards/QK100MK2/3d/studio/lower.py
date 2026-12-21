"""Rear assembly study from originals 07,12 & 30. Units mm; dimensions inferred.
Back coordinate system as 12.jpg CW90, +u towards USB, +v towards spacebar.
"""
from solid import *
from OCP.gp import gp_Trsf,gp_Ax1,gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
W=415.05;D=130.81; th=math.radians(7)
co=math.cos(th);si=math.sin(th); shoulder=-15.2; h=15.2+119*math.tan(th)
def tr(s,x):
 return BRepBuilderAPI_Transform(s,x,True).Shape()
def deck(s):
 x=gp_Trsf()
 x.SetValues(-1.,0.,0.,W, 0.,co,-si,0., 0.,-si,-co,-h)
 return tr(s,x)
def rear(s):
 x=gp_Trsf()
 x.SetValues(1.,0.,0.,0., 0.,0.,1.,-9., 0.,1.,0.,0.)
 return tr(s,x)
def put(n,m,s,r=0,t=0):
 if r:s=fil(s,r,t)
 add('lower.'+n,m,deck(s))
def face(n,m,s,r=0,t=0):
 if r:s=fil(s,r,t)
 put(n,m,rear(s))

def foot(x,y,key):
 f=cut(box(x-4.85,y-4.85,9.7,9.7,1.95,-.45,1.29),disk(x,y,2.42,.64,2))
 put('pad.'+key,'rubber',f,.42,1.29)
def plaque():
 # Back mark over silver-knurled insert. Native 12.jpg rotated CW, ROI (1630,2890).
 def scaled(points,rad):
  return [(207.525+(x-886+(y-193)*.182)/9.045,62+(y-193)/8.65,rad) for x,y in points]
 pts=[(90,140),(155,59),(230,59),(266,121),(435,121),(453,134),(475,121),(550,121),(569,135),(593,121),(763,121),(783,95),(838,95),(851,113),(1053,113),(1072,69),(1131,69),(1127,115),(1167,115),(1201,69),(1248,69),(1244,121),(1335,121),(1355,106),(1489,106),(1513,113),(1607,113),(1621,130),(1662,97),(1714,97),(1735,143),(1701,194),(1644,205),(1621,204),(1610,268),(1541,329),(1142,329),(1126,281),(1084,281),(1070,329),(1023,329),(1003,310),(985,310),(969,329),(916,329),(906,310),(867,310),(847,329),(779,329),(759,310),(734,310),(707,329),(552,329),(539,319),(517,329),(411,329),(400,319),(378,329),(92,329),(62,260),(74,175)]
 outline=scaled(pts,1.8)
 put('backplate','foil',slab(outline,-1.12,.075),.185,.075)
 glyphs=[
 [(89,235),(102,147),(166,81),(211,81),(232,143),(215,233),(231,235),(220,300),(192,300),(190,276),(158,300),(109,300)],
 [(276,143),(290,143),(274,225),(293,225),(315,143),(363,143),(352,225),(374,225),(396,143),(408,143),(364,300),(324,300),(337,202),(317,202),(290,300),(251,300)],
 [(415,212),(480,142),(531,142),(551,194),(548,222),(428,222),(422,246),(547,246),(496,300),(435,300),(412,255)],
 [(593,143),(627,143),(623,177),(635,177),(668,143),(708,143),(726,196),(723,218),(708,218),(707,202),(629,202),(623,237),(717,237),(705,300),(561,300),(574,237),(610,237),(616,202),(580,202)],
 [(756,142),(790,142),(796,118),(809,118),(805,142),(900,142),(886,204),(790,204),(782,239),(864,239),(868,224),(880,224),(875,253),(832,299),(791,299),(771,253),(776,204),(742,204)],
 [(917,127),(928,127),(935,162),(1012,162),(1034,127),(1046,127),(974,254),(956,300),(931,300),(937,255)],
 [(1087,90),(1099,90),(1090,136),(1165,136),(1204,90),(1218,90),(1166,162),(1154,221),(1173,300),(1158,300),(1141,253),(1066,253),(1053,300),(1041,300)],
 [(1195,212),(1259,142),(1311,142),(1330,194),(1327,222),(1206,222),(1202,246),(1327,246),(1275,300),(1212,300),(1191,255)],
 [(1350,127),(1362,127),(1367,162),(1444,162),(1466,127),(1478,127),(1406,254),(1389,300),(1363,300),(1369,255)],
 [(1458,211),(1525,134),(1586,134),(1606,195),(1594,195),(1588,187),(1483,187),(1471,211),(1597,211),(1585,252),(1535,300),(1474,300),(1454,237),(1455,222),(1572,222),(1581,211)]
 ]
 # Final S has two opposed horizontal slots.
 glyphs[-1]=[(1458,211),(1525,134),(1586,134),(1606,195),(1594,195),(1588,187),(1483,187),(1471,211),(1597,211),(1585,252),(1535,300),(1474,300),(1454,246),(1572,246),(1581,222),(1457,222)]
 for i,g in enumerate(glyphs):
  put('type.%02d'%i,'chrome',slab(scaled(g,.79),.075,.92),.106,.92)
 x,y,_=scaled([(1660,149)],0)[0]
 dot=cut(disk(x,y,3.67,.075,.92),slab(poly(x,y,10,.59,-29),-.5,1.2))
 for j,sp in enumerate(items(dot,TopAbs_SOLID)):put('dot.'+str(j),'chrome',TopoDS.Solid_s(sp),.11,.92)
 return slab(outline,-1.12,1)

def weight():
 # bottom wedge has a central relief with a stepped forward edge
 p=[(10.1,9,4.0),(W-10.1,9,4.0),(W-10.1,90.7,3.7),(308.2,90.7,3.3),(304.3,86.95,3.2),(110.75,86.95,3.2),(106.85,90.7,3.3),(10.1,90.7,3.7)]
 solid=fil(slab(p,-18.,0),1.33,0)
 # Slotted grooves with paired floating bars, a center seam and vent flutes.
 cutters=[plaque(),box(8,61.56,400,.65,.1,-.21,1)]
 for side,u in enumerate([22.1,W-22.1]):
  for j,v in enumerate([55.9,66.94]):
   cutters.append(box(u-5.95,v-1.79,11.9,3.58,1.6,-1.01,1))
   put('detail.%d.%d'%(side,j),'rose',box(u-4.68,v-.94,9.36,1.88,.88,-1.01,-.14),.26,-.14)
  cutters.append(box(u-5.06,21.3-5.06,10.12,10.12,2.05,-.45,1))
  foot(u,21.3,'rear'+str(side))
 for i in range(15):
  cutters.append(box(34.5+2.94*i,17.53,1.39,7.52,.668,-.92,1))
 for k in [0,1]:
  x,y=271.9+11.55*k,43.1
  cutters.append(box(x-4.35,y-4.35,8.7,8.7,1.31,-.63,1))
  pl=box(x-3.93,y-3.93,7.86,7.86,.90,-.63,-.025)
  for deg in [0,90]:
   pl=cut(pl,slab(poly(x,y,5.42,1.53,deg+45*k,.27),-.43,.2))
  put('sign.'+str(k),'rose',pl,.088,-.025)
 solid=cut(solid,*cutters)
 for i,x in enumerate((32.5,48.1)):
  q=8.3
  w=9.8-i*1.34
  solid=cut(solid,rear(box(x-w/2,q-2.1,w,4.2,1.92,-2.1,1.5)))
  face('sliderwell.'+str(i),'gasket',box(x-w/2+.08,q-2.02,w-.16,4.04,1.84,-2.1,-1.52))
  face('slider.'+str(i),'silk',box(x-2.99-i*.71,q-1.66,5.98,3.32,1.53,-1.52,1.41),.35,1.41)
  face('label.'+str(i),'label',box(x-6+i,10.80,12-2*i,2.1,.10,0,.016))
 x=382.1;q=6.35
 solid=cut(solid,rear(box(x-7.13,q-3.89,14.26,7.78,1.57,-4.25,1.9)))
 throat=box(x-7.06,q-3.82,14.12,7.64,1.51,-4.25,-1.94)
 throat=cut(throat,box(x-5.05,q-2.,10.1,4.,1.96,-4.45,-1.0))
 face('usb.collar','rose',throat,.21,-1.94)
 face('usb.shell','chrome',cut(box(x-4.93,q-1.93,9.86,3.86,1.88,-4.25,-2.07),box(x-4.52,q-1.57,9.04,3.14,1.55,-4.6,-1.2)),.061,-2.07)
 face('usb.cavity','dark',box(x-4.5,q-1.54,9.,3.08,1.5,-4.25,-3.83))
 face('usb.blade','gasket',box(x-3.29,q-.36,6.58,.72,.28,-3.83,-2.32),.12,-2.32)
 floor=box(-2,-22,420,175,2,shoulder,7)
 add('lower.weight','rose',cut(deck(solid),floor))

def build():
 weight()
 # Corner rounding follows the upper frame. A perimeter lip wraps around the bed.
 base=fil(box(0,0,W,D,5.1,shoulder,-8.55),.61,shoulder)
 base=fil(base,.19,-8.55)
 base=cut(base,box(1.09,1.07,412.87,128.67,4.43,-9.5,-8.0))
 # machining line just inside lower perimeter
 hair=cut(box(.94,.94,W-1.88,D-1.88,4.16,shoulder-1,shoulder+.28),
          box(1.36,1.36,W-2.72,D-2.72,3.74,shoulder-2,shoulder+1))
 base=cut(base,hair)
 for j,v in enumerate([3.12,D-3.12]):
  for i,u in enumerate([24.1,134.,W-134.,W-24.1]):
   base=cut(base,disk(u,v,2.24,shoulder-.30,shoulder+1.11))
   head=cut(disk(u,v,1.91,shoulder+.14,shoulder+1.11),slab(poly(u,v,1.64,.48,32,.16),shoulder,shoulder+.58))
   add('lower.anchor.%d.%d'%(j,i),'silk',head,.144,shoulder+.14)
 for side,x in enumerate((12.13,W-12.13)):
  v=119/co
  base=cut(base,deck(box(x-5.04,v-5.04,10.08,10.08,2.13,-1.48,2.1)))
  put('frontbed.'+str(side),'trim',box(x-4.83,v-4.83,9.66,9.66,1.99,-1.48,-.45))
  foot(x,v,'front'+str(side))
 base=cut(base,box(11.43,98.53,56.8,2.85,1.35,shoulder-.2,shoulder+1.74))
 add('lower.notch','trim',box(11.44,98.54,56.78,2.83,1.34,shoulder+1.72,shoulder+1.74))
 base=cut(base,box(113.3,92.21,188.45,9.53,4.39,shoulder-.9,shoulder+.77))
 flap=box(113.69,92.57,187.67,8.81,4.08,shoulder+.14,shoulder+.77)
 for j,x in enumerate([119.11,W-119.11]):
  flap=cut(flap,disk(x,97,2.21,shoulder,shoulder+1))
  add('lower.hatchscrew.'+str(j),'rose',cut(disk(x,97,1.99,shoulder+.17,shoulder+.77),slab(poly(x,97,4.3,.39,48,.07),shoulder,shoulder+.53)),.06,shoulder+.17)
 add('lower.hatch','pink',flap,.12,shoulder+.14)
 add('lower.base','pink',base)
