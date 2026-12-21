"""SOLO 60 / anodised red. Deck dimensions are fitted, not CNC measurements."""
from solid import *
from shapely import affinity as af
red='Anodised | vermilion'
tip='Anodised | edge'
coal='Graphite | ceramic'
steel='Nickel | satin'
dark='Shadow'
rub='Elastomer'
def materials(m):
 for p in [(red,'BB363D',.76,.405),(tip,'CE4349',.78,.31),('Recess','641621',.63,.43),('Text','F6F2E8',.32,.305),
  (coal,'26252B',.56,.412),('Black CNC','3B393D',.68,.33),(steel,'CBC9CB',.83,.327),('Brite','F1EDE7',.89,.216),
  ('Gunmetal','666269',.82,.263),(dark,'100F15',.15,.6),(rub,'1A191B',.01,.75),
  ('Silver carbon','87878E',.36,.47),('Switch frame','E4E2E0',.18,.41),('Dust','46434B',.05,.60)]:
  m.mat(*p)
def mark(x,y,w,h):
 # Squared O, open C and DIN-style S, four diamond separators.
 letters=[]
 for i,c in enumerate('CODE:SOLO'):
  u=1.19*i
  outer=rr(0,0,1,1,.225)
  o=outer-rr(.19,.18,.62,.64,.094)
  if c=='C':o=o-box(.56,.314,1.1,.687)
  if c=='D':o=(outer|box(0,0,.46,1))-rr(.19,.18,.62,.64,.086)
  if c=='E':o=box(0,0,.935,1)-box(.19,.185,1,.416)-box(.19,.593,1,.815)
  if c=='L':o=box(0,0,.197,1)|box(.05,.81,.92,1)
  if c=='S':o=(outer-box(-.2,.18,.81,.41)-box(.19,.59,1.28,.82))
  if c=='S':o=af.scale(o,xfact=-1,yfact=1,origin=(.5,.5))
  if c==':':o=sh.union_all([box(a-.117,b-.117,a+.117,b+.117) for a,b in [(.5,.14),(.5,.86),(.14,.5),(.86,.5)]])
  letters.append(af.translate(o,u,0))
 return af.translate(af.scale(sh.union_all(letters),w/10.52,h,origin=(0,0)),x,y)
def label(x,y,w,h):
 font={'M':'11101 10101 10101 10101 10101','A':'11111 10001 11111 10001 10001','T':'11111 00100 00100 00100 00100','R':'11110 10010 11110 10100 10010','I':'1 1 1 1 1','X':'10001 01010 00100 01010 10001','[':'11 10 10 10 11','L':'1000 1000 1000 1000 1111','B':'11110 10010 11111 10001 11111',']':'11 01 01 01 11'}
 blocks=[];pos=0
 for ch in 'MATRIX[LAB]':
  for j,line in enumerate(font[ch].split()):
   for i,t in enumerate(line):
    if t=='1':blocks.append(box(pos+i-.12,j-.1,pos+i+1.12,j+1.1))
  pos+=len(line)+1.3
 return af.translate(af.scale(sh.union_all(blocks),w/(pos-1.3),h/5,origin=(0,0)),x,y)
def deck(m):
 # The continuous red rim has a large rear chamfer. Front bevel is the lettered face.
 m.frame='deck'
 part='01 / Milled surround'
 clear=rr(X-.27,Y-.25,15*U+.54,5*U+.5,1.74)
 def skin(i,b,f):return rr(i,b,W-2*i,D-b-f,.78-i*.2)
 top=skin(.43,4.42,2.98)
 lip=rr(X-.49,Y-.47,15*U+.98,5*U+.94,1.96)
 m.face(part,red,top-lip,0)
 m.loft(part,tip,[(clear,-.23),(lip,0)],True)
 m.wall(part,red,clear,-3.63,-.23)
 rings=[(skin(0,.62,1.611),-3.63),(skin(.015,.73,1.644),-3.52),(skin(.29,4.14,2.665),-.14),(top,0)]
 m.loft(part,red,rings[0:3]);m.loft(part,tip,rings[2:])
 m.face(part,red,rings[0][0]-clear,-3.63,False)
 # Badge lies on the continuation of the forward bevel; engrave through the face.
 m.frame='badge'
 front='02 / Etched grip'
 text=mark(6.55,4.05,38.6,3.20)
 logo=rr(W-44.7,3.95,37.8,3.91,.34)
 f=box(.19,3.61,W-.19,9.23)-text-logo
 m.extrude(front,red,f,-4.45,0)
 m.extrude(front,'Recess',text,-4.45,-.41)
 m.extrude('03 / MATRIX inset',coal,logo,-4.45,.032)
 m.extrude('03 / MATRIX inset',steel,label(W-43.94,4.51,36.14,2.76),.026,.19)
 m.extrude(front,tip,box(.45,9.23,W-.45,9.385),-4.33,-.075)
 m.frame='backwall'
 n='04 / Hinge relief'
 # Aligned split rear shell. Fully open under the centre beam.
 q=box(.18,3.61,W-.18,16.36)-rr(16.7,9.15,W-33.4,16,1.52)
 m.extrude(n,red,q,-5.96,lambda y:-.62-.119*(y-3.61))
 m.frame='deck'
 for x in (0,W-5.75):
  m.extrude('05 / Cheek webs',red,box(x+.14,2.66,x+5.64,13.15),-15.37,-3.62)
  m.extrude('05 / Cheek webs',red,box(x+.13,8.28,x+5.59,D-2.34),lambda y:-3.68-np.maximum(0.03,(y-63)*.119),-3.61)
 # Fixed hinge link; the open wedge remains visible outside the keybed.
def plate(m):
 m.frame='deck'
 holes=[];sockets=[];clips=[]
 spec=grid()
 for k in spec:
  x,y=k['x'],k['y'];u=k['u']
  holes.append(rr(x-7.03,y-7.03,14.06,14.06,.35))
  if u>=2:
   pitch=50 if u==6.25 else 11.93
   for side in [-1,1]:
    sx=x+pitch*side
    holes.append(rr(sx-3.5,y-6.95,7,14.1,.36)|box(sx-1.95,y-8.03,sx+1.95,y+8.03))
    holes.append(box(min(x,sx),y-3.45,max(x,sx),y+3.45))
    clips.append(box(sx-3.22,y-6.4,sx+3.22,y+6.4))
  sockets.append(box(x-6.84,y-6.84,x+6.84,y+6.84))
  m.key(k)
 pp=rr(X+.48,Y+.21,U*15-.96,U*5-.42,1.55)
 for xx in [76,472,868]:
  x,y=platepos(xx,1596);pp=pp|rr(x-1.53,y-2.8,3.06,5.6,.74)
 for xx in [95,292,601,868]:
  x,y=platepos(xx,1881);pp=pp|rr(x-1.53,y-2.8,3.06,5.6,.74)
 for xx,yy in pins:holes.append(circle(*platepos(xx,yy),.98))
 p=pp-sh.union_all(holes)
 m.extrude('11 / Silver carbon · SOLO63','Silver carbon',p,-7.46,-5.96)
 m.extrude('12 / Plate stabilisers',coal,sh.union_all(clips),-8.87,-4.11)
 m.extrude('13 / Translucent housings','Switch frame',sh.union_all(sockets),-9.35,-4.56)
 m.extrude('14 / Switch tops','Dust',sh.union_all(sockets).buffer(-1.35,join_style='mitre'),-4.56,-3.2)
 m.extrude('15 / Socket rails',dark,rr(X-.29,Y-.28,15*U+.58,5*U+.56,2.21),-11.31,-9.48)
 m.extrude('16 / Foam',rub,rr(5.5,6.3,W-11,D-12.4,2.4),-12.05,-11.32)
def chassis(m):
 m.frame='flat'
 slots=af.scale(sh.union_all([rr(x,21.65,7,28.95,2.35)for x in (2.4,301-9.4)]),xfact=W/301,yfact=1,origin=(0,0))
 p=rr(.18,.6,W-.36,D-1.04,1.12)-slots
 opening=rr(4.05,4.33,W-8.1,D-8.9,1.68)
 m.extrude('20 / Base lip',coal,p,2.85,3.65)
 m.extrude('21 / Support tray',coal,p-opening,3.65,5.46)
 m.extrude('22 / Floor',rub,opening-slots,3.64,4.18)
 m.frame='front'
 m.extrude('23 / Gasket',dark,box(.65,-7.29,W-.65,-4.8),-4.37,-1.29)
 # Front left bright knurled contact
 m.extrude('24 / Thumb detail',dark,rr(8.40,-6.20,22.35,2.6,.3),-1.43,-.36)
 for i in range(39):
  m.extrude('24 / Thumb detail',coal,box(8.55+i*.56,-6.17,8.81+i*.56,-3.67),-.36,-.24)
 m.frame='deck'
 for x in [12.5,55,W/2,W-55,W-12.5]:
  for y in [14,83]:
   m.extrude('25 / Tray posts',coal,circle(x,y,2.15),-(H+(D-y)*S-4.5)/C,-11.95)
def sides(m):
 # Profile normalised against the side still. Rear at x=0, front at x=D.
 for side in ('left','right'):
  m.frame=side;group='30 / '+side+' lever'
  path=Polygon([(0,-8.32),(6.54,-18.84),(91,-17.1),(100,-16.85),(106.3,-11.57),(106.3,-4.42),(103.3,-2.29),(5.45,-2.29)])
  path=path.buffer(-.58).buffer(.58,quad_segs=4)
  gap1=rr(14.77,-14.26,36.1,7.95,1.16)
  gap2=Polygon([(55.05,-14.17),(90.22,-13.81),(102.18,-9.12),(102.18,-6.27),(73.6,-6.27),(73.6,-1),(55.05,-1)])
  gap2=gap2.buffer(-.81).buffer(.81,quad_segs=4)
  opening=gap1|gap2|box(16.5,-8,49.77,-.7)
  path=path-opening
  m.extrude(group,coal,path,-.34,3.85)
  m.face(group,'Black CNC',path-path.buffer(-.22),3.87)
  m.extrude(group+' / Spring rail','Black CNC',rr(17.07,-6.28,32.17,4,.41),-.52,3.41)
  m.extrude(group+' / Slider',coal,rr(74,-13.79,16.43,7.14,.38),-.22,2.63)
  for i in range(4):
   m.extrude(group+' / Grip','Black CNC',rr(79.76+i*1.36,-12.73,.64,4.44,.26),2.62,2.83)
  m.extrude(group+' / Accent',red,rr(54.9,-6.24,18.53,4.12,.18),-1.03,.24)
  m.extrude(group+' / Pivot seat','Black CNC',circle(17,-18.23,5.08),-4.71,-.33)
  for mat,r,deep in [('Gunmetal',4.7,-.27),('Brite',4.12,-.19),('Gunmetal',3.67,-.14),('Nickel | satin',3.05,-.08)]:
   m.extrude(group+' / Pivot',mat,circle(17,-18.23,r),-.35,deep)
  m.extrude(group+' / Visible web',dark,Polygon([(8,-20),(9,-6),(103,-6),(93,-13.5),(18,-24)]),-5.85,-4.82)
  m.extrude(group+' / Retainer',coal,Polygon([(86,-6.25),(86,-14.2),(91,-14.25),(103,-9.2),(103,-6.25)]),-.86,-.36)
  m.extrude(group+' / Wedge rail','Gunmetal',Polygon([(12,-23.69),(19,-24.6),(74,-16.6),(63,-16.55)]),-4.45,-2.94)
  # Rod centred in open slot. Circular section swept from rear to front.
  m.frame='flat'
  cx=.1 if side=='left' else W-.1
  for t in range(24):
   a,b=t*math.pi/12,(t+1)*math.pi/12
   def point(w,d):return [cx+2.64*math.cos(w),d,10.22+2.64*math.sin(w)]
   u,v,w,z=point(a,11.9),point(a,74.5),point(b,74.5),point(b,11.9)
   m.add(group+' / Pull shaft',steel if side=='left' else 'Gunmetal',[[u,w,v],[u,z,w]])
def rear(m):
 m.frame='rear'
 logo='40 / CODE medallion'
 m.extrude('41 / Backplane',coal,rr(2.7,-22.4,W-5.4,18.14,.7),-7.62,-4.46)
 for x in [0.52,W-16.49]:
  m.extrude('42 / Edge stack','Gunmetal',box(x,-16.11,x+15.95,-5.12),-5.2,-1.62)
  for j in range(5):m.extrude('42 / Edge stack',steel,rr(x,-15.62+2.1*j,15.87,1.66,.29),-1.69,-1.05)
 for x in [32,W-76]:
  m.extrude('43 / Knuckle',steel,box(x,-22.88,x+44,-16.8),-5.12,-1.99)
  for j in range(7):m.extrude('43 / Knuckle','Brite',box(x,-22.73+j*.802,x+44,-22.42+j*.802),-2.02,-1.87)
  m.extrude('44 / Hinged cover','Black CNC',box(x,-16.8,x+44,-11.32),-5.5,lambda v:-2.12+(v+16.8)*.28)
  m.extrude('44 / Hinged cover',coal,box(x,-11.32,x+44,-5.2),-5.5,-.584)
 for x in [76,W-83.6]:
  m.extrude('45 / Brushed bridge',steel,rr(x,-23.32,7.6,14.87,.31),-5.0,-1.92)
  m.extrude('45 / Brushed bridge','Brite',rr(x,-11.3,7.6,4.25,.41),-2.35,lambda v: -2.32+np.sqrt(np.maximum(0,2.16**2-(v+9.175)**2)))
 m.extrude('45 / Brushed bridge',steel,box(81,-23.41,W-81,-21.8),-4.6,-1.91)
 m.extrude('46 / Balance cutout',dark,rr(85.4,-20.9,W-170.8,12.29,1.34),-4.52,-4.4)
 for x in [86.1,W-130.2]:
  m.extrude('46 / Balance ribs','Black CNC',rr(x,-9.04,44.12,3.89,.6),-4.54,-2.17)
  m.extrude('46 / Balance ribs',coal,rr(x+4.8,-19.64,30.27,7.6,.77),-4.55,-4.02)
 m.extrude(logo,red,rr(W/2-33.62,-19.8,67.24,7.34,.53),-4.55,-2.45)
 letters=af.scale(mark(W/2-26,-18.76,52,5.18),xfact=-1,yfact=1,origin=(W/2,0))
 m.extrude(logo,'Text',letters,-2.45,-2.32)
 for x in [W/2-30.7,W/2+30.7]:
  m.extrude(logo,'Brite',circle(x,-16.18,1.86),-2.47,-1.42)
  m.face(logo,dark,Point(x,-16.18).buffer(.98,quad_segs=3),-1.41)
 # GH60 electronics use a leftward USB connection. Not visible head-on in the reference.
 x=25.13
 m.extrude('47 / USB-C shell',steel,rr(x-4.76,-16.55,9.52,3.78,1.88),-4.54,-2.66)
 m.extrude('47 / USB-C insert',dark,rr(x-4.46,-16.27,8.92,3.23,1.61),-2.68,-2.58)
 m.extrude('47 / USB-C tongue','Gunmetal',rr(x-3,-14.94,6,.57,.26),-2.62,-2.54)
def build():
 m=Model();materials(m)
 deck(m);plate(m);chassis(m);sides(m);rear(m)
 from bottom import bottom
 bottom(m)
 m.finish()
 dump(HERE/'keys.json',grid())
 print('Nodes',len(m.g['nodes']),'bytes',len(m.bin))
if __name__=='__main__':build()
