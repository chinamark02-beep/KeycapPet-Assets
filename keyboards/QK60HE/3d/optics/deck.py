from tools_d import *
import json
from pathlib import Path
from side import pt
def parts():
 # 01 top: row widths in units of 19.05. Individually punched 61 wells.
 out=[]
 # closure behind the rear bar
 out.append(('Tray_rear','shell',fil(slab(0,-144.1,144.1,[(59.30,1.45,.04),(60.45,2.58,.2),(60.45,5.65),(59.3,5.65)]),.05)))
 out.append(('Tray_ribbon','rose',block(-144.08,144.08,46.6,59.66,5.65,5.90)))
 def rect2(x,y,w,h,r):return [(x-w/2,y-h/2,r),(x+w/2,y-h/2,r),(x+w/2,y+h/2,r),(x-w/2,y+h/2,r)]
 profile=rect2(0,0,285.50,95.62,1.1)
 def build(a,b,profile=profile):return slab(2,a,b,profile)
 plate=build(-1.3,0)
 widths=[[1]*13+[2],[1.5]+[1]*12+[1.5],[1.75]+[1]*11+[2.25],[2.25]+[1]*10+[2.75],[1.25]*3+[6.25]+[1.25]*4]
 from OCP.BRep import BRep_Builder
 from OCP.TopoDS import TopoDS_Compound
 holes=TopoDS_Compound()
 maker=BRep_Builder();maker.MakeCompound(holes)
 for row,ww in enumerate(widths):
  x=-15/2
  for u in ww:
   c=(x+u/2)*19.05;v=(2-row)*19.05
   maker.Add(holes,build(-2,1,rect2(c,v,14.12,14.12,.49)))
   if u>=2:
    span=50 if u>6 else 11.94
    for sign in [-1,1]:
     maker.Add(holes,build(-2,1,rect2(c+sign*span,v,8.77,10.66,.5)))
   x+=u
 # Side photo, white assembly, aligned with the keybed. The camera sees through
 # open space over the outer rim. There is no opaque wall between rim and rail.
 low=5.71
 L,R=-49.64,45.5
 top,under,back=6.26,13.68,16.85
 co=cos(radians(5.5))
 def band(x0,x1,a,b,lo=L,hi=R):
  section=slab(0,x0,x1,[(lo,land(lo)-a),(hi,land(hi)-a),(hi,land(hi)-b),(lo,land(lo)-b)])
  return common(section,block(x0-1,x1+1,-55,47,low,40))
 # The 61 openings and the upturned lateral rims share the same bearing.
 # The underside beneath the front row tapers to the tray floor.
 plate=incline(remove(plate,holes))
 out.append(('Mount_cutouts','opal',plate))
 out.append(('Mount_lightguide','light',incline(build(-3.79,-1.3))))
 pcb=common(incline(build(-(under-8.5)*co,-3.79)),block(-145,145,-51,47,low,40))
 out.append(('Mount_pcb','steel',pcb))
 cushion=band(-143.71,143.71,under,back,hi=45.17)
 out.append(('Mount_cellular_foam','foam',cushion))
 # Keep 0.34 mm setback of the porous edge behind the engraved opal lip.
 shell=band(142.75,144.05,top,under,lo=-52.58)
 from edgecut import chamfer
 shell=chamfer(shell,.094,lambda x,y,z:abs(x-144.05)<1e-5 and abs(land(y)-z-top)<.0001)
 shell=chamfer(shell,.11,lambda x,y,z:abs(x-144.05)<1e-5 and abs(land(y)-z-under)<.0001 and 0<y<40)
 def engraved(s,outline,hole=None):
  tool=slab(0,143.88,144.23,outline)
  if hole is not None:tool=remove(tool,slab(0,143.76,144.38,hole))
  return remove(s,tool)
 def mark(Y,t,r=0):
  return (Y,land(Y)-t,r)
 shell=engraved(shell,[mark(-36.05,11.38,.15),mark(17.55,11.38,.15),mark(17.55,12.16,.15),mark(-36.05,12.16,.15)])
 for j in range(3):
  a=-44.3+2.91*j
  shell=engraved(shell,[mark(a,6.97,.17),mark(a+1.34,6.97,.17),mark(a+5.60,12.23,.14),mark(a+4.24,12.23,.14)])
 # Triangular recess behind the front through-window.
 shell=engraved(shell,[mark(-50.82,8.76,.41),mark(-46.16,12.32,.42),mark(-50.82,12.32,.38)])
 paths=json.loads(Path(__file__).with_name('side-marks.json').read_text())
 # Read the mark from the outside on BOTH plates. Resolve the 06 drawing's
 # ambiguous numerals from the clear macro. Do not mirror the lettering.
 def letters(face,reverse=False):
  def word(u,v):
   y,z,_=pt(u,v);a=y-1.55
   return mark(16.48-a if reverse else a,land(y)-z)
  for index,contour in paths.items():
   if index not in ('22','23','24','25','26','28','29','30','31','33'):continue
   inner={'25':'27','29':'32','31':'35'}.get(index)
   face=engraved(face,[word(*q) for q in contour],[word(*q) for q in paths[inner]] if inner else None)
  def xy(a,b):
   return mark(16.48-a if reverse else a,b)
  outer=[xy(12.73+.47*cos(t*pi/10),7.58+.47*sin(t*pi/10)) for t in range(20)]
  inner=[xy(12.73+.27*cos(t*pi/10),7.58+.27*sin(t*pi/10)) for t in range(20)]
  face=engraved(face,outer,inner)
  face=engraved(face,[xy(14.5,7.87),xy(14.96,7.87),xy(14.96,9.39),xy(14.5,9.39)])
  # Recessed squared 6, zero with a diagonal bar and two lowercase letters.
  def carve(s,pts,keep=()):
   tool=slab(0,143.88,144.23,[xy(*q) for q in pts])
   for loop in keep:tool=remove(tool,slab(0,143.8,144.4,[xy(*q) for q in loop]))
   return remove(s,tool)
  face=carve(face,[(17.08,7.37),(18.98,7.37),(18.98,7.81),(17.53,7.81),(17.53,8.19),
                   (18.98,8.19),(18.98,9.68),(17.08,9.68)],
                   [[(17.53,8.61),(18.51,8.61),(18.51,9.25),(17.53,9.25)]])
  face=carve(face,[(19.41,7.37),(21.31,7.37),(21.31,9.68),(19.41,9.68)],
           [[(19.83,7.81),(20.63,7.81),(19.83,8.85)],[(20.09,9.24),(20.89,8.2),(20.89,9.24)]])
  face=carve(face,[(21.73,7.12),(22.11,7.12),(22.11,7.89),(23.13,7.89),(23.13,9.17),(22.76,9.17),(22.76,8.23),(22.11,8.23),(22.11,9.17),(21.73,9.17)])
  face=carve(face,[(23.44,7.89),(24.99,7.89),(24.99,8.18),(24.13,8.82),(24.99,8.82),(24.99,9.18),(23.44,9.18),(23.44,8.87),(24.28,8.24),(23.44,8.24)])
  for index in ('34','36'):
   loop=[]
   for p in paths[index]:
    y,z,_=pt(*p)
    loop.append(mark(y-2.64,land(y)-z-.08))
   face=engraved(face,loop)
  return face
 other=letters(shell,True)
 shell=letters(shell)
 out.extend([('Mount_plate_edge_L','opal',reflect(other)),('Mount_plate_edge_R','opal',shell)])
 # A recessed support directly below the black strip. Its hidden extent is inferred.
 rib=band(137.6,143.42,back,27,lo=-11,hi=45.08)
 both(out,'Mount_support','shell',rib)
 return out
