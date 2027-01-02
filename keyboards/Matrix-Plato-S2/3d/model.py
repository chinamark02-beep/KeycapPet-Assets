"""Rebuild the WKL assemblies from the keyboard drawings and the Hose master."""
from engrave import *
from shapely.ops import unary_union
def materials(m):
 for name,color,metal,rough in [
  ('Ceramic coat','D99D4A',.028,.54),('CNC return','D99D4A',.038,.445),
  ('Lower case','D99D4A',.032,.565),('UV ink','FFF5D4',.05,.55),('Contact shadow','875920',.12,.63),
  ('Smoke','292934',.14,.55),('Glass','CCD3D1',.32,.27),('Satin aluminium','C9C6C4',.78,.405),
  ('Edge nickel','F7F4F4',.89,.245),('Palladium','99999E',.81,.32),('Smoked nickel','57575F',.69,.365),
  ('Poron','18191F',0,.96),('Plate','282831',.29,.57),('Silicone','565357',.06,.77),('Switch','F5ECE0',.01,.53)]:
  m.mat(name,color,metal,rough)
 for i,c in enumerate(['C1C5D2','B599B7','FFE098','DE855D','F8D180','D9F1EE','8DDDD4']):m.mat('Petal %d'%i,c,.47,.295)

def aperture(x,y,w,h):
 return box(X+x*U-.27,y-.27,X+(x+w)*U+.27,y+h*U+.27)
def openings():
 mods=aperture(0,Y1,15,5)
 for x in (1.5,12.5):
  mods-=box(X+x*U+.27,Y1+4*U+.27,X+(x+1)*U-.27,D)
 pads=[aperture(x,Y,w,1) for x,w in ((0,1),(2,4),(6.5,4),(11,4),(15.25,3))]
 pads.extend([mods,aperture(15.25,Y1,3,2),aperture(16.25,Y1+3*U,1,1),aperture(15.25,Y1+4*U,3,1)])
 for i in (0,2):
  y=Y1+2*U+22
  pads.append(box(NAV+i*U-.27,y,NAV+(i+1)*U+.27,y+7.32))
 return unary_union(pads).buffer(1.29).buffer(-2.57).buffer(1.28)
def deck(m):
 # Tangent return from a 1.35 mm edge radius to the bowed front and rear.
 def perimeter(i,b):
  return rr(i,b,W-2*i,D-2*b,8.1-i,segments=56)
 rings=[(perimeter(.82,1.64),-19.9),(perimeter(.3,1.07),-19.7),(perimeter(.1,.75),-19.36)]
 rings+= [(perimeter(0,.0086*(z+10)**2),z) for z in np.linspace(-19,-1.3,21)]
 for a in np.arange(5,91,2.5):
  d=1.36*(1-math.cos(math.radians(a)))
  rings.append((perimeter(d,.65+d),-1.36+1.36*math.sin(math.radians(a))))
 name='00 / WKL monocoque'
 # Derive a single tangent field across the colour/return boundary.
 m.rounded_skin(rings)
 m.loft(name,'Ceramic coat',rings[:-12],port=orient(rr(W/2-6.3,10.5,12.6,5.45,1.6),1))
 m.loft(name,'CNC return',rings[-13:])
 cutouts=openings()
 m.face(name,'Ceramic coat',rings[-1][0]-cutouts,0)
 m.wall(name,'Ceramic coat',cutouts,0,-6.6)
 m.face(name,'Lower case',rings[0][0],-19.9,False)
 m.face(name,'Contact shadow',rings[-1][0]-cutouts,-6.6,False)
 m.extrude('05 / FR4 and foam','Plate',rr(4.4,6,W-8.8,D-12,3),-10,-7.23)
 for k in grid():
  x,y=k['x'],k['y']
  if k['code']=='CapsLock':x-=.25*U
  m.extrude('06 / Dampers','Poron',box(x-7.32,y-7.32,x+7.32,y+7.32),-7.26,-6.83)
  m.extrude('07 / MX housings','Switch',box(x-6.64,y-6.64,x+6.64,y+6.64),-6.83,-6.12)
  m.extrude('08 / Stems','Switch',box(x-2,y-.63,x+2,y+.63)|box(x-.63,y-2,x+.63,y+2),-6.12,-5.96)
  m.key(k)
 plaque(m)

def heel(m):
 m.frame='base'
 name='10 / Tapered heel'
 # In the inverted coordinate frame the top of the wedge is the 6-degree seam.
 seam=lambda y:1.7-(21.5+(D*.5-y)*math.tan(TILT)+D*.5*S-19.9/C)
 outer=[(rr(3.5,7.6,356,125.1,8.6),seam),(rr(3.5,7.6,356,125.1,8.6),-.96),
        (rr(3.66,7.76,355.68,124.78,8.44),-.43),(rr(4,8.1,355,124.1,8.1),-.13),
        (rr(4.48,8.58,354.04,123.14,7.62),0)]
 m.loft(name,'Lower case',outer)
 m.face(name,'Lower case',outer[0][0],seam,False)
 recess=[(rr(26.22,30.42,310.56,81.46,21.9),-2.88),(rr(26.22,30.42,310.56,81.46,21.9),-1.37),
         (rr(22.36,26.56,318.28,89.18,25.76),-.09),(rr(22,26.2,319,89.9,26.12),0)]
 m.loft(name,'CNC return',recess,True)
 m.face(name,'Contact shadow',recess[0][0],-2.88)
 stamp=rr(W/2-14.4,123.1,28.8,6.4,3.18)
 m.face(name,'Lower case',outer[-1][0]-recess[-1][0]-stamp,0)
 m.wall(name,'Contact shadow',stamp,0,-.38)
 m.face(name,'Lower case',stamp,-.38)
 m.extrude('14 / Heel stamp','CNC return',word('PLATO',W/2-11.7,124.55,23.4,3.5,.11),-.38,.04)
 weight(m)
 for x in [17.8,W-17.8]:
  for y in [15,126.25]:
   m.extrude('15 / Foot rim','Contact shadow',rr(x-5.5,y-3.25,11,6.5,3.1),0,.14)
   m.rounded('16 / Anti slip','Silicone',x-5.16,y-3,10.32,6,2.99,.07,1.7,.72)
 for x in [6.9,W-6.9]:
  for y in [11.8,128.6]:
   m.extrude('17 / Corner bore','Contact shadow',circle(x,y,2.44),-.32,.11)
   m.extrude('18 / Screws','Palladium',circle(x,y,1.78),.11,.36)
   m.face('18 / Screws','Smoke',Point(x,y).buffer(.99,quad_segs=3),.37)
 m.frame='port'
 m.extrude('19 / USB-C opening','Smoke',rr(W/2-6.3,10.5,12.6,5.45,1.6),-2.72,-2.55)
 m.extrude('20 / USB-C sleeve','Edge nickel',rr(W/2-4.64,11.49,9.28,3.52,1.7),-2.55,-.61)
 m.extrude('21 / USB-C socket','Poron',rr(W/2-4.35,11.77,8.7,2.96,1.4),-.61,-.60)
 m.extrude('22 / USB-C tongue','Smoked nickel',rr(W/2-3,12.91,6,.68,.33),-.60,-.54)

def build():
 manifest()
 m=Model()
 materials(m);deck(m);heel(m)
 m.finish()
 print('nodes:',len(m.g['nodes']),'buffer:',len(m.bin))
if __name__=='__main__':build()
