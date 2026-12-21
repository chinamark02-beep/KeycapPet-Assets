"""SOLO reverse. Positions digitised from the reverse photo, 5 pixels/mm."""
from solid import *
from shapely.geometry import LineString
from shapely.affinity import scale,rotate

class ReverseDrawing(Model):
 """Transform rectified photo millimetres to the actual case extents."""
 def __init__(self,model):
  self.model=model
  self.mat=model.mat
 def add(self,name,mat,v):
  self.model.add(name,mat,np.asarray(v)*[W/301,D/112,1])

def stroke(coords,w):
 return LineString(coords).buffer(w/2,quad_segs=3,join_style='round',cap_style='square')

def microtype(text,x,y,w,h,wt):
 # A small centreline alphabet for the two lines of laser engraving.
 letters={
 'A':'060110506166/0363','B':'06005061625303635364655606','C':'60000666',
 'D':'06004061654606','E':'60000666/0353','F':'600006/0353',
 'G':'600006666333','H':'0006/6066/0363','I':'1050/3036/1656',
 'L':'000666','M':'0600336066','N':'06006660','O':'0006666000',
 'P':'0600606303','R':'0600606303/3366','S':'600003636606',
 'T':'0060/3036','V':'003660','W':'0006336660','X':'0066/0660',
 'Y':'003360/3336','Z':'00600666','2':'006063030666','0':'0006666000/0660',
 '1':'113036/1656','5':'600003636606','/':'0660',
 }
 adv=w/(len(text)-.26)
 paths=[]
 for i,c in enumerate(text):
  if c==' ':continue
  for s in letters[c].split('/'):
   paths.append(stroke([(x+adv*(i+int(u)*.123),y+int(v)*h/6)for u,v in zip(s[::2],s[1::2])],wt))
 return sh.union_all(paths)

def nameplate(m,silver,edge,ink,dark,polish):
 name='Base.MatrixLab'
 p=rr(103.35,19.8,94.3,48.7,2.0)
 for x in (106.25,301-106.25):
  for y in (22.7,65.97):
   p=p-circle(x,y,2.12)
   m.extrude(name,dark,circle(x,y,2.18),-1.64,-1.16)
   m.rounded(name,polish,x-1.83,y-1.83,3.66,3.66,1.82,-1.19,-.55,.37)
   m.extrude(name,ink,Point(x,y).buffer(.86,quad_segs=2),-.56,-.525)
   m.extrude(name,edge,circle(x,y,.51),-.528,-.49)
 notch=rr(129.4,65.35,42.2,4.2,.94)
 m.extrude(name,edge,p-notch,-1.62,-1.07)
 m.extrude(name,silver,p.buffer(-.16)-notch,-1.09,-.98)
 m.extrude(name,silver,rr(129.8,65.72,41.4,2.49,.55),-1.62,-1.08)
 # Coordinates in the rectified photograph. Hand-traced angular mark.
 logo=[
 [(534,137),(551,137),(551,233),(534,233)],
 [(555,137),(578,137),(605,170),(597,191),(573,163),(573,233),(555,233)],
 [(623,137),(640,137),(640,154),(633,154),(614,200),(649,200),(649,217),(607,217),(601,233),(582,233)],
 [(643,137),(686,137),(686,233),(668,233),(668,153),(643,153)],
 [(689,137),(726,137),(736,142),(739,150),(739,185),(734,194),(727,198),(715,198),(740,233),(718,233),(689,196),(689,182),(721,182),(721,153),(689,153)],
 [(746,137),(763,137),(763,233),(746,233)],
 [(769,137),(790,137),(815,185),(790,233),(769,233),(794,185)],
 [(820,203),(831,203),(831,222),(842,222),(842,233),(820,233)],
 [(849,175),(861,175),(861,222),(867,222),(867,233),(849,233)],
 [(890,175),(898,175),(898,186),(896,186),(886,210),(898,210),(898,221),(882,221),(877,233),(866,233)],
 [(901,175),(921,175),(929,182),(929,199),(926,203),(929,206),(929,226),(922,233),(901,233),(901,222),(917,222),(917,209),(901,209),(901,198),(917,198),(917,186),(901,186)],
 [(938,175),(963,175),(963,205),(950,205),(950,186),(938,186)]]
 mark=sh.union_all([Polygon([(x/5,y/5) for x,y in poly]) for poly in logo])
 m.extrude(name,ink,mark.buffer(.13,quad_segs=2),-1.02,-.93)
 m.extrude(name,polish,mark,-.95,-.855)
 lines=[[(533,233),(533,133),(916,133),(916,171),(966,171),(966,207)],
        [(793,137),(819,185),(793,232),(816,232),(816,199),(846,199),(846,170),(914,170)],
        [(689,203),(689,233),(712,233)],[(577,171),(577,232),(616,137)],
        [(611,232),(662,232)],[(933,213),(933,230),(977,230)],
        [(899,138),(899,144)]]
 for k in (1,-1):
  def mirror(coords):return [(753+k*(i-753),j)for i,j in coords]
  lines += [mirror([(533,238),(533,256),(548,256),(548,268),(573,268),(573,244),(544,244)]),
            mirror([(589,238),(589,280),(532,280),(532,294),(543,294),(543,305),(533,305),(533,301)])]
 lines += [[(599,y),(909,y)]for y in (240,259,264,269,274,279)]
 deco=sh.union_all([stroke([(x/5,y/5) for x,y in a],.315)for a in lines]+[
  circle(187.95,29.37,3.31)-circle(187.95,29.37,2.98),
  microtype('R',187,28.1,1.9,2.6,.4),
  microtype('SOLO IN CODE EDITION MATRIX',120.36,48.87,60.9,2.24,.61),
  microtype('POWERED BY MATRIXLAB SINCE 2015',110.75,59.0,80.05,2.23,.36)])
 m.extrude(name,ink,deco,-1.0,-.92,False)

def legend(m,metal,side):
 n='Base.CodeSolo'
 def stamp(p):
  p=p.buffer(.12,quad_segs=2)
  m.extrude(n,side,p,-1.58,-.82,False)
  m.extrude(n,metal,p.buffer(-.115,quad_segs=2),-.835,-.735,False)
 def glyph(c,x,w):
  y=28.34;h=14.52
  o=rr(x,y,w,h,5.44)
  hole=rr(x+4.69,y+4.04,w-9.38,h-8.08,2.5)
  if c=='O':p=o-hole
  if c=='D':p=(o|box(x,y,x+6,y+h))-((hole|box(x+4.69,y+4.04,x+7.4,y+h-4.04)))
  if c=='C':p=o-(hole|box(x+7,y+6.09,x+w+1,y+h-6.09))
  if c=='E':
   p=box(x,y,x+w,y+h)
   for j in (3.86,8.76): p=p-rr(x+4.75,y+j,w,1.87,.85)
  if c=='L':p=box(x,y,x+4.95,y+h)|box(x,y+h-4.04,x+w,y+h)
  if c=='S':
   p=(rr(x,y,w,8.83,4.32)-box(x+6,y+3.5,x+w+1,y+5.42)) | (rr(x,y+h-8.83,w,8.83,4.32)-box(x-1,y+h-5.42,x+w-6,y+h-3.5))
  stamp(p)
 for g,x,w in zip('CODESOLO',[35,53.55,72.15,89.55,199.72,217.1,235.95,250.42],[16.6,16.33,15.57,12.16,15.2,16.3,12.2,16.4]):glyph(g,x,w)

def bottom(m):
 m.frame='base'
 m=ReverseDrawing(m)
 W,D=301,112
 metal=m.mat('Base.Graphite','464349',.6,.43)
 face=m.mat('Base.Satin','514E50',.6,.39)
 panel=m.mat('Base.Rail','403D40',.56,.39)
 side=m.mat('Base.Facet','2A292C',.48,.4)
 dark=m.mat('Base.Cavity','141416',.32,.55)
 rubber=m.mat('Base.Silicone','1E1C1D',.07,.72)
 red=m.mat('Base.Latch','E34541',.52,.36)
 rededge=m.mat('Base.LatchEdge','982427',.46,.48)
 silver=m.mat('Base.Silver','E6E4E1',.6,.31)
 edge=m.mat('Base.BrightCut','B3B1B0',.75,.26)
 ink=m.mat('Base.Etch','484649',.45,.39)
 polish=m.mat('Base.Polish','89898B',.94,.16)
 n='Base.Undertray'
 holes=[rr(x,21.65,7,28.95,2.35) for x in (2.4,W-9.4)]
 p=rr(0,0,W,D,1.82)-sh.union_all(holes)
 m.extrude(n,side,p,-2.85,-1.72)
 m.extrude(n,metal,p.buffer(-.18),-1.74,-1.55,False)
 m.extrude(n,dark,rr(101.55,17.4,97.9,51.6,1.9),-1.58,-1.49)
 top=rr(35,3.6,W-70,22.25,.58)-rr(101.55,17.4,97.9,26,1.9)
 panels=[top,rr(35,45.7,66.52,22.2,.56),rr(W-101.52,45.7,66.52,22.2,.56)]
 for q in panels:
  m.extrude(n,side,q,-1.57,-.88,False)
  m.extrude(n,face,q.buffer(-.15),-.89,-.76,False)
 legend(m,face,side)
 nameplate(m,silver,edge,ink,dark,polish)
 for k in (0,1):
  def reflect(q):return scale(q,-1,1,origin=(W/2,0)) if k else q
  def xx(x,w):return W-x-w if k else x
  lock='Base.Latch.'+str(k)
  for i in range(8):
   x=xx(12.2,14.65);y=21.86+3.77*i
   q=rr(x,y,14.65,2.22,.35)
   b=rr(x+.23,y+.23,14.19,1.76,.12)
   m.loft(n,metal,[(q,-1.57),(q,-.98),(b,-.75)])
   m.face(n,metal,b,-.75)
  pad='Base.Feet'
  for x,y,w,d,mat in ((3.47,3.5,26.75,11.3,metal),(9.36,101.5,23.0,10.04,edge)):
   a=xx(x,w)
   m.extrude(pad,dark,rr(a-.44,y-.45,w+.88,d+.87,1.95),-1.58,-1.4,False)
   m.rounded(pad,mat,a,y,w,d,1.64,-1.46,-.9,.22)
   # Recess the mark so the silicone makes contact with the floor.
   def tread(i):
    return rr(a+2.57+i,y+d/2-3.14+i,w-5.14-2*i,6.28-2*i,3.11-i)
   m.loft(pad,rubber,[(tread(0),-.96),(tread(0),-.7),(tread(.094),-.35),
                       (tread(.35),-.094),(tread(.7),0)])
   logo=microtype('MATRIXLAB',a+w/2-6.67,y+d/2-.97,13.34,1.94,.235)
   m.face(pad,rubber,tread(.7)-logo,0)
   m.wall(pad,dark,logo,0,-.13)
   m.face(pad,dark,logo,-.13)
  m.rounded(lock,dark,xx(.04,30.02),53.6,30.02,19.78,1.59,-1.59,-1.35,.11)
  base=rr(.32,54.27,28.97,18.57,1.42)
  m.extrude(lock,rededge,reflect(base),-1.4,-.98,False)
  cuts=[rr(4.25,56.4+5.74*i,2.95,3.1,.84)for i in range(3)]
  cuts+=[stroke([(12.45,56.93),(25.12,56.93),(26.29,57.85),(26.29,70.25)],.52)]
  for j in range(4):
   cuts.append(rotate(Polygon([(14.47,58.65),(23.43,58.65),(18.95,62.94)]),90*j,origin=(18.95,63.9)))
  m.extrude(lock,red,reflect(base.buffer(-.13)-sh.union_all(cuts)),-1,-.685,False)
  for c in cuts:
   if c.area>4:m.extrude(lock,red,reflect(c.buffer(-.31)),-1.03,-.923,False)
 rail='Base.Rails'
 m.extrude(rail,dark,box(.14,73.04,W-.14,73.95),-1.56,-1.48,False)
 for i in range(2):
  shape=Polygon([(6.32,75.45),(70.47,75.45),(70.47,84.25),(41.82,84.25),(41.82,92.36),(6.32,92.36)])
  if i:shape=scale(shape,-1,1,origin=(W/2,0))
  m.extrude(rail,side,shape.buffer(.36),-1.56,-1.26,False)
  m.extrude(rail,panel,shape.buffer(.14),-1.27,-1.06,False)
 for i in range(4):
  m.rounded(rail,metal,44.05,87.04+3.83*i,W-88.1,1.72,.31,-1.56,-.91,.2)
 for i in range(18):
  for x in (73.35+3.95*i,W-73.35-3.95*i):
   for y in (76.34,80.05,83.76):
    m.extrude(rail,metal,box(x-.89,y-.8,x+.89,y+.8),-1.59,-.93,False)
 for x,y in ((146.65,80.05),(154.35,80.05),(150.5,76.34),(150.5,83.76)):
  m.extrude(rail,metal,rr(x-1.04,y-.94,2.08,1.88,.28),-1.59,-.93,False)
