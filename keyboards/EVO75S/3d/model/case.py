"""EVO75S, dimensions in mm. Top-view inputs Y towards the user. Output X right, Y back, Z upwards."""
from cad import *
from OCP.gp import gp_Trsf,gp_Ax1
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.GeomAbs import GeomAbs_C2
from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus
from itertools import combinations
import sys
W,H=323.35,143.42
alpha=math.radians(7.)
def transform(s,x,y,z,phi):
 tr=gp_Trsf()
 tr.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0)),phi)
 tr.SetTranslationPart(gp_Vec(x,-y,z))
 return BRepBuilderAPI_Transform(s,tr,True).Shape()
def loft(curves,linear=False):
 builder=BRepOffsetAPI_ThruSections(True,linear,1e-6)
 builder.SetMaxDegree(3)
 for curve in curves:builder.AddWire(curve)
 builder.Build()
 assert builder.IsDone()
 return builder.Shape()
def ring(x,y,r,R,z,h):
 return cut(disk(x,y,R,z,h),disk(x,y,r,z-.1,h+.1))
def radial(name,mat,x,y,r,z,t,edge=.04):
 add(name,mat,disk(x,y,r,z,t),edge,t)
def profile(d,z):
 return path(rect(d,d,W-2*d,H-2*d,10.3-d),z)
holes=[(8.83,12.24,19.94,19.86,1.05),(34.22,12.24,85.02,19.86,.98),(123.2,12.24,76.95,19.86,.99),
       (204.11,12.24,85.02,19.86,.98),(294.58,12.24,19.94,19.86,1.05)]
main=[(8.83,37.63,1.15),(314.52,37.63,1.15),(314.52,95.58,1.12),(295.500,95.58,.55),
      (295.500,113.78,.55),(314.52,113.78,1.03),(314.52,133.72,1.1),(256.46,133.72,.91),
      (256.46,114.64,.45),(247.95,114.64,.44),(247.95,133.72,.98),(8.83,133.72,1.12)]
# The two aperture banks flank F1 & F12 inside the corresponding long keywell.
def upper():
 s=box(0,0,W,H,10.3,-18.75,.55)
 s=fil(fil(s,.92,.55),.67,-18.75)
 lip=loft([profile(2.51,0),profile(1.54,.55),profile(1.54,1.5)],True)
 s=cut(s,lip)
 s=fil(s,.25,0)
 # The housing has a lower recess. Leave an apron around the key plate.
 s=cut(s,box(1.82,1.82,W-3.64,H-3.64,8.48,-19,-17.61),
       box(4.66,5.35,W-9.32,H-10.7,6.32,-18,-6.49))
 s=cut(s,*[box(*region,-7,.9) for region in holes],slab(main,-7,.9),box(297.41,97.80,18.88,13.8,2.23,-7,.9))
 s=fil(s,.135,0)
 add('01.frame','anod',s)
 block('02.foam','foam',5.14,6.12,W-10.28,H-12.24,5.8,-11.3,-8.56)
def grids():
 for n,x in enumerate([38.13,W-38.13]):
  y=22.17
  plate=box(x-3.69,y-9.68,7.38,19.36,.78,-5.8,-.22)
  plate=fil(plate,.18,-.22)
  # Perforated metal cover with a recessed continuous light guide.
  plate=cut(plate,box(x-3.05,y-8.98,6.1,17.96,.61,-6,-.51))
  for a in range(3):
   for r in range(11):
    plate=cut(plate,disk(x+1.21*(a-1),y+1.38*(r-5),.316,-1.0,.45))
  add(f'03.matrix.{n}','brushed',plate)
  block(f'03.guide.{n}','matrix',x-2.99,y-8.95,5.98,17.9,.63,-5.68,-.54,.16)
def optic():
 x,y=304.43,104.69
 block('04.carrier','smoke',297.62,97.97,18.45,13.43,2.17,-7.36,-3.3)
 # Top plate, circular through bore and four slotted corner details.
 a=fil(box(x-6.5,y-6.5,13,13,1.73,-2.96,.31),.21,.31)
 a=cut(a,disk(x,y,6.01,-4,1))
 for i in [-1,1]:
  for h in [-1,1]:
   q=poly(x+5.08*i,y+5.08*h,1.92,.91,-i*h*45,.4)
   a=cut(a,slab(q,.088,.6))
   add('04.stud.'+str(i)+'.'+str(h),'bright',slab(poly(x+5.08*i,y+5.08*h,1.78,.80,-i*h*45,.36),.09,.432),.108,.432)
 add('04.star','brushed',a,.048,.31)
 for name,mat,r,R,z,top,ed in [('outer','chrome',5.53,5.96,-2.96,.352,.096),('halo','halo',4.59,5.51,-2.95,.222,.084),
  ('return','chrome',4.31,4.57,-2.96,.31,.094),('socket','violet',3.07,4.30,-2.97,.11,.31),('bead','darkMetal',2.80,3.05,-2.94,-.06,.085)]:
  add('04.'+name,mat,ring(x,y,r,R,z,top),ed,top)
 radial('04.plunger','brushed',x,y,2.69,-2.21,.56,.385)
 radial('04.cap','bright',x,y,2.25,.56,.575,0)
 # Rotated EVO monogram cut into the right-hand, round-ended plaque.
 a=slab([(311.84,98.02,.44),(316.0,98.02,1.94),(316,111.36,1.94),(311.84,111.36,.44)],-2.96,-.01)
 a=fil(a,.117,-.01)
 # The letterforms are interrupted by the original stencil gaps.
 segs=[(313.91,100.87,1.92,.23,0),(313.91,101.46,1.69,.23,0),(313.91,102.06,1.92,.23,0),
 (313.45,104.79,1.57,.24,40),(314.45,104.79,1.57,.24,-40)]
 for X,Y,w,h,t in segs:
  a=cut(a,slab(poly(X,Y,w,h,t,.067),-.176,.11))
 outer=box(312.90,107.91,2.04,1.34,.52,-.176,.11)
 inner=box(313.13,108.14,1.58,.88,.3,-.2,.19)
 a=cut(a,cut(outer,inner))
 add('04.nameplate','bright',a)
 for i in range(3):
  block('04.prism.'+str(i),'light',310.97,101.12+2.79*i,.83,1.42,.19,-3.27,-.83)

# Midspan datum for the physical desk. The bottom of the wedge is flat
# relative to the table. In deck coordinates it rises towards the typist.
bottomZ=-27.96
def baseplane(s):
 return transform(s,W/2,H/2,bottomZ,-alpha)
def backplane(s):
 return transform(s,64.37,18.05,-26.56,math.radians(-110))
def bezel(w,h,r,z,t):
 return box(-w/2,-h/2,w,h,r,z,t)
def rear(slot):
 # USB-C entry and tri-mode slider share a single machined flat.
 slot=cut(slot,backplane(bezel(40.53,8.93,4.32,-1.13,7.1)))
 usb=-9.27; slide=8.09
 for cx,w,h in [(usb,10.20,4.52),(slide,10.19,5.48)]:
  slot=cut(slot,backplane(box(cx-w/2,-h/2,w,h,h*.494,-6,.2)))
 add('06.rear.pocket','shade',backplane(box(slide-5,-2.65,10,5.30,2.6,-5.36,-2.17)))
 radialPart=fil(disk(slide+.56,0,2.17,-2.15,-.47),.22,-.47)
 add('06.rear.slider','chrome',backplane(radialPart))
 add('06.rear.switch','brushed',backplane(fil(disk(slide+.56,0,1.82,-.47,-.29),.11,-.29)))
 trim=box(usb-4.76,-1.92,9.52,3.84,1.85,-5.7,-1.14)
 trim=cut(trim,box(usb-4.45,-1.63,8.90,3.26,1.57,-5.92,.06))
 add('06.rear.usb','chrome',backplane(fil(trim,.088,-1.14)))
 add('06.rear.liner','smoke',backplane(box(usb-5,-2.19,10,4.38,2.15,-5.98,-5.71)))
 add('06.rear.contact','shade',backplane(fil(box(usb-3.41,-.36,6.82,.72,.29,-5.705,-1.9),.14,-1.9)))
 for i in range(10):
  add('06.rear.pin'+str(i),'gold',backplane(box(usb-2.42+.52*i,-.395,.19,.032,.015,-5.10,-2.42)))
 return slot
def cushion(i,x,y):
 # Work locally on the bottom plane. Rubber outer rim and inset flat inner disc.
 pad=cut(disk(x,y,5.28,-1.205,.378),disk(x,y,3.11,-1.66,-.69))
 add('07.foot.'+str(i),'rubber',baseplane(fil(pad,.342,-1.205)))
 add('07.foot.inlay.'+str(i),'sole',baseplane(fil(disk(x,y,3.06,-.75,-.69),.027,-.75)))
def lower():
 lid=fil(box(1.97,1.97,W-3.94,H-3.94,8.33,-18.76,-17.69),.245,-18.76)
 # Waist curvature is lofted with rounded-rectangle stations. At the shoulder
 # the first derivative runs nearly parallel to the flat lip.
 curves=[]
 for d,left,back,r,front in [(0,6.92,9.13,22.7,136.48),(.25,8.56,11.03,21.7,133.77),(1,10.28,13.45,20.9,131.53),
  (2.5,11.78,15.37,19.3,129.87),(4.6,13,16.61,18.42,128.66),(9.6,15.71,18.52,17.61,127),
  (12.1,17.07,19.475,17.10,126),(14.6,18.42,20.43,16.65,125),(17,19.77,21.34,16.25,124.2),(19.3,21.04,22.22,16.01,123.5),(21.65,22.35,23.10,15.79,123)]:
  curves.append(path(rect(left,back,W-left*2,front-back,r),-18.74-d))
 body=loft(curves)
 body=cut(body,baseplane(box(-210,-120,420,240,1,-38,0)))
 s=BRepAlgoAPI_Fuse(lid,body).Shape()
 # Narrow bevel around the recessed rebate catches a grazing reflection.
 ledge=loft([path(rect(-w/2,-h/2,w,h,r),z) for w,h,r,z in
  [(271.44,77.01,24.50,-1),(271.44,77.01,24.50,-.005),(270.66,76.23,24.11,.31),(270.66,76.23,24.11,.51)]],True)
 s=cut(s,baseplane(ledge),baseplane(bezel(261.04,68.74,19.39,-2,2.89)))
 # Foot positions as seen looking at the underside with the USB-C port at top.
 for i,(x,y) in enumerate([(a*129.0,-37.4) for a in [-1,1]]+[(a*135.63,46.70) for a in [-1,1]]):
  s=cut(s,baseplane(disk(x,y,5.44,-2,.395)))
  cushion(i,x,y)
 s=rear(s)
 add('05.waist','base',s)
 # Lip surrounding the mirror panel remains visible as a second fitted level.
 add('05.weight.reveal','shade',baseplane(bezel(260.94,68.65,19.35,2.60,2.86)))
 plate=fil(bezel(260.23,67.94,19.01,-.217,2.59),.42,-.217)
 add('05.weight','mirror',baseplane(plate))
def run():
 upper();grids();optic();lower()
 meta={n:{'bounds':shape(s).round(5).tolist(),'cm3':round(vol(s)/1000,6)} for n,m,s in parts}
 assert len(parts)==len(meta)
 print('valid',len(parts))
 clashes=[];tested=0
 for (n,_,a),(m,_,b) in combinations(parts,2):
  aa=meta[n]['bounds'];bb=meta[m]['bounds']
  if min(np.minimum(aa[3:],bb[3:])-np.maximum(aa[:3],bb[:3]))<=.0001:continue
  tested+=1
  common=BRepAlgoAPI_Common(a,b);assert common.IsDone()
  v=abs(vol(common.Shape()))
  if v>.0001:clashes.append([n,m,round(v,5)])
 print('pairs',tested,'overlaps',clashes)
 assert not clashes
 out=TopoDS_Compound();builder=BRep_Builder();builder.MakeCompound(out)
 for _,_,s in parts:builder.Add(out,s)
 writer=STEPControl_Writer();writer.Transfer(out,STEPControl_AsIs)
 fp=str(root/'EVO75S-StarGrey.step')
 assert writer.Write(fp)==IFSelect_RetDone
 reader=STEPControl_Reader()
 assert reader.ReadFile(fp)==IFSelect_RetDone
 reader.TransferRoots()
 model=reader.OneShape()
 assert BRepCheck_Analyzer(model).IsValid()
 counts=len(list(items(model,TopAbs_SOLID)))
 assert counts==len(parts)
 result={'solids':counts,'checks':tested,'overlaps':clashes,'parts':meta,'stepSha256':hashlib.sha256(Path(fp).read_bytes()).hexdigest()}
 (root.parent/'review/cad.json').write_text(json.dumps(result,indent=2))
 data=[dict(name=n,mat=m,**mesh(s)) for n,m,s in parts]
 (root/'body.json').write_text(json.dumps(data,separators=(',',':')))
if __name__=='__main__':run()