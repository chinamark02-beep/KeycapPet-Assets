"""Vector cut paths in millimetres for the plaque and the weight."""
from solid import *
from shapely import affinity
font={
 'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f','D':'1e11111111111e',
 'E':'1f10101e10101f','F':'1f10101e101010','G':'0f10101711110f','H':'1111111f111111',
 'I':'1f04040404041f','J':'0702020212120c','K':'11121418141211','L':'1010101010101f',
 'M':'111b1515111111','N':'11191915131311','O':'1f11111111111f','P':'1f11111f101010',
 'Q':'0e11111115120d','R':'1e11111e141211','S':'0f10100e01011e','T':'1f040404040404',
 'U':'1111111111110e','V':'111111110a0a04','W':'11111115151b11','X':'11110a040a1111',
 'Y':'11110a04040404','Z':'1f01020408101f','2':'1f01011f10101f',':':'00040400040400',
 ' ':'00000000000000','(':'02040808080402',')':'08040202020408','>':'0004021f020400',
 '♡':'0a1511110a0400'}
def word(s,x,y,w,h,fat=0):
 sx=w/(len(s)*6-1);sy=h/7
 parts=[]
 for i,c in enumerate(s):
  for j,bits in enumerate(bytes.fromhex(font[c])):
   for k in range(5):
    if bits&(16>>k):
     u,v=x+sx*(i*6+k),y+sy*j
     parts.append(box(u-.0001,v-.0001,u+sx+.0001,v+sy+.0001))
 result=sh.union_all(parts).simplify(.0003)
 return result.buffer(fat,join_style='mitre') if fat else result

def flower(m,title,x,y,r,z,phase=0):
 # A semicircular outer lobe joins a narrower foot. Each petal has a
 # turned edge, enamel face and low nickel carrier behind the enamel.
 core=r*.375
 m.extrude(title,'Smoked nickel',circle(x,y,core+.42),z,z+.9)
 for j in range(7):
  a=math.radians(-115+j*360/7+phase)
  def pt(d):return (x+d*math.cos(a),y+d*math.sin(a))
  shape=sh.union_all([circle(*pt(r*.704),r*.287),circle(*pt(r*.481),r*.139)]).convex_hull
  m.extrude(title,'Palladium',shape,z+.06,z+.85)
  m.extrude(title,'Petal %d'%j,shape.buffer(-.095),z+.85,z+1.08)
  m.face(title,'Petal %d'%j,shape.buffer(-.17),z+1.096)
 m.extrude(title,'Palladium',circle(x,y,core),z+.9,z+1.12)
 m.extrude(title,'Smoked nickel',circle(x,y,core-.53),z+1.12,z+1.18)
 m.extrude(title,'Satin aluminium',circle(x,y,core-.72),z+1.18,z+1.42)
 for j in range(14):
  a=j*math.pi/7
  m.face(title,'Glass' if j%2 else 'Edge nickel',circle(x+(core-.27)*math.cos(a),y+(core-.27)*math.sin(a),.147),z+1.13)
def plaque(m):
 y=Y1+2*U
 cx=NAV+2.44*U
 flower(m,'01 / Seven petal badge',cx,y+9,8.48,.15)
 for s,x,dy,w in [('LET',2.1,2,6.7),('LIFE BE♡UTIFUL',2.1,6.5,32.6),('LIKE',2.1,11.1,9),('>',31,11.1,4)]:
  m.extrude('02 / Pixel type','UV ink',word(s,NAV+x,y+dy,w,3.35,.025),0,.062)
 ring=sh.union_all([affinity.rotate(box(NAV+4,y+15.7,NAV+4.76,y+16.5),45*j,(NAV+4.38,y+18)) for j in range(8)])
 m.extrude('02 / Pixel type','UV ink',ring,0,.065)
 tag=word('MATRIX',cx-7.6,y+17.65,15.2,2.5,.046)
 m.face('03 / Hallmark','Contact shadow',tag,.02)
 m.face('03 / Hallmark','CNC return',tag.buffer(-.065),.035)
 for i in (0,2):
  x=NAV+i*U
  part='04 / Light pipe '+str(i//2+1)
  m.rounded(part,'Smoke',x-.07,y+22.15,U+.14,7.03,1.2,-2.24,-.66,.3)
  for j in range(2):
   v=y+23.27+j*2.54
   slot=rr(x+1.82,v+.42,U-3.64,.96,.47)
   rail=rr(x+.15,v,U-.3,1.82,.28)-slot
   m.extrude(part,'Satin aluminium',rail,-.7,-.15)
   m.extrude(part,'Glass',slot,-.64,-.28)

def weight(m):
 x=W/2
 # The relief is read with USB up, viewed from below.
 plate=rr(x-154.8,30.85,309.6,80.6,21.4)
 med=circle(x,47.85,9.65)
 section=rr(x-29.2,60.6,58.4,8.25,3.34)
 sub=rr(x-79,73.6,158,7.85,.45)
 title=word('ONE THING',x-78.6,83.6,157.2,21.8,.42)
 slots=sh.union_all([box(x-82,84.2+2.48*j,x+82,85.27+2.48*j) for j in range(9)])
 lines=title & slots
 brands=sh.union_all([affinity.rotate(word('MATRIX',v-13,68.7,26,4.88,.105),90) for v in (x-148,x+148)])
 name='11 / Bead blasted weight'
 voids=med|section|sub|lines|brands
 m.face(name,'Satin aluminium',plate-voids,-1.23)
 m.wall(name,'Edge nickel',plate,-2.68,-1.23)
 m.face(name,'Satin aluminium',plate,-2.68,False)
 for shape,metal,depth in [(section,'Smoked nickel',.62),(sub,'Palladium',.32),(lines,'Palladium',.44),(brands,'Palladium',.3),(med,'Smoke',1.52)]:
  m.face(name,metal,shape,-1.23-depth)
  m.wall(name,'Palladium',shape,-1.23,-1.23-depth)
 flower(m,'12 / Weight inlay',x,47.85,8.85,-2.73,21)
 name='13 / Chapter two'
 m.extrude(name,'Edge nickel',word('(SECTION2)',x-26.8,62.02,53.6,5.2,.16),-1.85,-1.2)
 m.extrude(name,'Smoked nickel',word('PLATO SERIES : THE CHAPTER 2',x-70.4,74.91,147.9,5.25,.17),-1.55,-1.22)
 m.extrude(name,'Smoked nickel',Polygon([(x-77.9,74.5),(x-73.3,77.46),(x-77.9,80.48)]),-1.55,-1.22)
