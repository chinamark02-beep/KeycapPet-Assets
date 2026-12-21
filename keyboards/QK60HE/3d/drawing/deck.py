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
 profile=rect2(0,0,287.18,95.62,1.1)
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
 # switch flange and controller stack
 out.append(('Mount_cutouts','silver',incline(remove(plate,holes))))
 out.append(('Mount_lightguide','light',incline(build(-3.79,-1.3))))
 out.append(('Mount_pcb','dark',incline(build(-4.34,-3.79))))
 # 06-SIDE shows a broad opal flange vertically enclosing the electronics in the window.
 # Flange surfaces are at the margins of the plate and back under the cutout.
 shell=slab(0,143.6,144.05,[(-49.74,5.8),(-49.74,land(-49.74)-4.76),(31,land(31)-4.62),(33.1,land(33.1)-8.64),(45.3,land(45.3)-8.64),(45.3,5.8)])
 groove=slab(0,143.91,144.2,[(-34,7.22),(-34,7.67),(20.3,12.91),(20.3,12.46)])
 shell=remove(shell,groove)
 for j in range(3):
  a=-43+2.98*j
  shell=remove(shell,slab(0,143.89,144.2,[(a,10.36+j*.28),(a+1.52,10.5+j*.28),(a+6.4,6.94+j*.28),(a+4.93,6.8+j*.28)]))
 other=shell
 paths=json.loads(Path(__file__).with_name('side-marks.json').read_text())
 for index,contour in paths.items():
  if index in ('27','32','35'):continue
  pocket=slab(0,143.935,144.21,[pt(u,v) for u,v in contour])
  inner={'25':'27','29':'32','31':'35'}.get(index)
  if inner:pocket=remove(pocket,slab(0,143.81,144.25,[pt(u,v) for u,v in paths[inner]]))
  shell=remove(shell,pocket)
 # An asymmetric graphic is traced again on 05-left, not reflected.
 paths=json.loads(Path(__file__).with_name('left-marks.json').read_text())
 def L(u,v):
  return 60.45-(u-110)*120.9/5880,1.15+(2115-v)*29.85/1508
 for index,contour in paths.items():
  if index=='85':continue
  pocket=slab(0,143.939,144.17,[L(u,v) for u,v in contour])
  if index=='83':pocket=remove(pocket,slab(0,143.81,144.25,[L(u,v) for u,v in paths['85']]))
  other=remove(other,pocket)
 out.extend([('Mount_applique_L','light',reflect(other)),('Mount_applique_R','light',shell)])
 return out
