"""Sparse survey of a single QK60 HE in owner photos. Only dependency is NumPy.
Use the full image, including the margins. Change marks below then rerun.
Units mm in the original Three.js coordinates, image coordinates 1000x750 pixels.
"""
from pathlib import Path
import json
import numpy as np
BASE=Path(__file__).resolve().parent
# Common EXIF 35 mm-equivalent focal length 46, native 4:3 images.
F=46*np.hypot(1000,750)/np.hypot(36,24)
# name -> (image, initial yaw, elevation, roll, distance, horizontal & vertical offset, crop)
cameras={
 'owner-front':('front',0,.53,0,480,0,-13,[31,382,938,103]),
 'handheld':('front-right',.77,.36,-.06,430,0,-10,[17,215,948,435]),
 'owner-deck':('top',0,1.43,-.01,454,8,16,[28,232,910,399]),
 'esc':('esc-detail',-1.35,1.11,-.01,230,-10,-94,[22,0,950,470]),
 'side-lit':('side-lit',-1.55,.11,.1,315,0,-25,[22,96,978,344]),
 'side-left':('left',-1.56,.05,.09,345,0,10,[120,269,865,291])
}
# Separately recorded image marks (not model projections).
# A = resection anchors. H = check points unused for the pose fit.
# T = targets for unregularized 3D triangulation after resection.
# Some A and H points use the packaged model as scale/control, *not* factory CAD.
obs={}
def record(names,marks):
 for k,role,xyz,*uv in marks:
  assert k not in obs and len(uv)==len(names)
  obs[k]={'role':role,'model':xyz,'uv':{n:xy for n,xy in zip(names,uv) if xy is not None}}
record(['owner-front','handheld','owner-deck'],[
 ('frontBaseL','A',[-144.1,-14.45,60.0],[74,461],[45,372.2],None),
 ('frontBaseR','A',[144.1,-14.45,60.0],[941,463],[677,616.8],None),
 ('crownEdgeL','A',[-92.65,1.93,58.59],[222,420],[121.5,362.6],[197.4,596.9]),
 ('crownEdgeR','A',[92.65,1.93,58.59],[785.7,420.8],[520,500],[753.6,603.3]),
 ('wingBreakL','H',[-116.25,2.19,58.53],[153,420.1],[85,349.4],[128.5,596.5]),
 ('wingBreakR','H',[116.25,2.19,58.53],[859.3,420.5],[590,524.8],[823.1,605.3]),
 ('frontCornerL','A',[-144.6,2.5,53.52],[72.7,409.1],[50,329.3],[44.2,581.8]),
 ('frontCornerR','A',[144.6,2.5,53.52],[943.4,410],[691.2,546.4],[908.7,593.6]),
 ('escIcon','A',[-135.58,10.58,-38.01],[155.8,264.5],[261,247],[75.4,304.1]),
 ('backspaceIcon','A',[112.7,10.58,-38.01],[802.5,263],[797.1,366.1],[820.3,316.9]),
 ('keyA','A',[-103.77,7.20,-3.62],[224.5,314.5],[245.8,289.5],[171.7,411.4]),
 ('keyQ','A',[-108.12,8.18,-23.03],[222.5,288.5],[277.8,271.5],[161.2,354.5]),
 ('keyCtrlL','H',[-135.56,8.16,37.85],[105.4,370.1],[104.3,303.4],[65.4,534.3]),
 ('keyFn','H',[127.2,8.16,37.85],[882.3,370],[669.8,479.4],[859.6,546.6]),
 ('rearCornerR','A',[148.43,4.90,-54.8],[882.3,254.4],[932.6,392.3],[913.5,270.1]),
 ('rearCornerL','A',[-148.43,4.90,-54.8],[141.8,255.2],None,[49.1,257.5]),
 ('slotL','T',[-111.72,-7.70,60.11],[172.1,445.0],[95.5,375],None),
 ('slotR','T',[111.72,-7.70,60.11],[840.0,446.2],[567.7,553.8],None),
 ('portL_bevel','T',[-128.6,-3.64,60.11],[118.6,435.7],[64.9,357],None),
 ('portL_upper','T',[-141.35,-3.64,60.11],[81.4,435.7],[49.1,350.6],None),
 ('portL_lower','T',[-141.03,-10.58,60.11],[83.7,453.4],[53.7,366],None),
 ('portR_bevel','T',[128.6,-3.64,60.11],[895.1,437.0],[621.4,559.9],None),
 ('portR_upper','T',[141.35,-3.64,60.11],[933.8,437.0],[663.2,575.3],None),
 ('portR_lower','T',[141.03,-10.58,60.11],[932.2,454.8],[663.7,601.3],None),
 ('portR_inner','T',[124.94,-10.58,60.11],[878.9,454.8],[608.3,580.6],None)
])
record(['owner-deck','esc'],[
 ('legend1','A',[-118.35,10.75,-35.16],[127.6,313.7],[226,146]),
 ('legend2','A',[-98.91,10.71,-34.77],[188,315],[248,38]),
 ('legendWin','A',[-111.35,8.17,38.07],[138.7,536.1],[760,112]),
 ('legendCaps','A',[-129.83,7.37,-.34],[86.7,418.8],[476,233]),
 ('legendShift','A',[-130.07,8.0,18.2],[82,475.7],[619,229]),
 ('legendTab','H',[-134.77,8.37,-19.75],[75.8,362],[330,254]),
 ('badgeTopBack','T',[-141.03,7.24,-56.99],[68.6,251.2],[53.6,292]),
 ('badgeTopFront','T',[-141.03,7.24,-47.72],[67.7,276.9],[119.3,292]),
 ('badgeFootBack','T',[-144.47,2.34,-54.53],[60.5,258.2],[70.1,324.7]),
 ('badgeFootFront','T',[-144.47,2.34,-47.72],[60.1,280.1],[120.6,324.7]),
 ('badgeLogo','T',[-129.18,7.24,-52.38],[104.0,266.1],[104,218]),
 ('grooveBack','T',[-114.77,7.24,-53.55],[148.4,263.1],[116,133.7]),
 ('grooveFront','T',[-114.77,7.24,-50.40],[148.0,272.1],[135.6,133.7])
])
for k,uv in [('keyCtrlL',[766,258]),('escIcon',[188,250]),('keyQ',[332,94]),('keyA',[468,74])]:
 obs[k]['uv']['esc']=uv
record(['side-lit','side-left','esc'],[
 ('upperScrew','T',[-148.0,-3.695,57.092],[970.5,335.7],[945.8,452.2],[903,385]),
 ('lowerScrew','T',[-148.0,-11.851,56.55],[959.6,397.7],[941.5,506.6],[893,415]),
 ('middleScrew','T',[-148.0,-19.43,-15.71],[378.8,393.2],[452.8,507.3],[384.2,431.5]),
 ('towerBreak','A',[-148.4,4.81,-29.79],[264,186],[358,334],[242,346]),
 ('railFront','A',[-148.4,2.56,51.78],[935.4,279.1],[915,407],[863.3,353.9]),
 ('railApex','A',[-148.4,-4.35,11.05],[594,295],[635.7,422.1],[555,373]),
 ('lowerApex','H',[-148.4,-10.97,14.95],[625,351],[661.4,471.5],[592,394]),
 ('railFoot','A',[-148.4,-17.06,34.34],[774,422],[790.4,527.1],[728.9,432.6]),
 ('edgeHeel','A',[-148.4,-26.12,-58.39],[57,406],[169.1,522.1],[130,449.3]),
 ('windowBack','A',[-148.4,1.26,-42.14],[166,211],[277.8,353],[154.7,358.5]),
 ('latchTop','H',[-149.75,-5.95,-31.52],[251,270],[345,400.4],[244,388.3]),
 ('latchHeel','A',[-149.75,-18.76,-41.6],[180,367],[278.7,484.1],[208.4,437.3]),
 ('railReturn','A',[-148.4,-2.26,-24.05],[311,251],[399.7,388.7],[295.2,371.0]),
 ('frontWindow','A',[-148.4,-3.261,51.892],[933.1,327.2],[914.9,444.1],[870.1,385.3])
])

record(['handheld'],[
 ('heelBack','A',[148.4,-23.71,-60.23],[931.6,475.2]),
 ('frontScrewR','A',[146.55,-3.695,57.09],[697.3,579.5]),
 ('lowerScrewR','H',[146.55,-11.85,56.55],[697.7,609.4]),
 ('middleScrewR','A',[147.36,-19.43,-15.71],[858.4,522.4])
])

# Cross the top left edge with the side view and weight the longer legends less.
obs['badgeTopBack']['uv']['side-lit']=[79.1,143.8]
obs['badgeTopFront']['uv']['side-lit']=[146.4,150.2]
obs['escIcon']['uv']['esc']=[187.8,251]
obs['frontCornerL']['uv']['esc']=[887,333.7]
obs['frontCornerL']['sigma']=2.5
obs['legendShift']['sigma']=4
obs['legendCaps']['sigma']=4
def basis(p):
 yaw,elev,roll,dist,dx,dy,focal=p
 d=np.array([np.sin(yaw)*np.cos(elev),np.sin(elev),np.cos(yaw)*np.cos(elev)])
 r=np.array([np.cos(yaw),0.,-np.sin(yaw)])
 u=np.cross(d,r)
 x=np.cos(roll)*r+np.sin(roll)*u
 y=np.cos(roll)*u-np.sin(roll)*r
 return dist*d+dx*x+dy*y,d,x,y

def project(p,X):
 pos,d,x,y=basis(p)
 rel=X-pos
 return np.stack([500+(rel@x)/(-rel@d)*p[-1],375-(rel@y)/(-rel@d)*p[-1]],axis=-1)
def params(name,marks,fp=F):
 dat=[v for v in marks.values() if v['role']=='A' and name in v['uv']]
 pts=np.array([v['model'] for v in dat])
 pix=np.array([v['uv'][name] for v in dat])
 conf=np.array([v.get('sigma',1.65) for v in dat])
 def loss(p):
  err=(project(p,pts)-pix)/conf[:,None]
  robust=np.sqrt(2/(1+np.sqrt(1+np.sum(err**2,axis=1)/4)))
  return np.append((err*robust[:,None]).ravel(),(p[-1]-fp)/(.045*fp))
 p=np.array([*cameras[name][1:-1],fp],float)
 step=np.array([1e-6]*3+[1e-4]*4)
 damp=.0005
 for i in range(48):
  base=loss(p)
  jac=np.stack([(loss(p+h)-base)/s for h,s in zip(np.diag(step),step)],axis=1)
  gram=jac.T@jac
  delta=np.linalg.solve(gram+damp*np.diag(gram.diagonal()+1e-7),-jac.T@base)
  if np.linalg.norm(loss(p+delta))<np.linalg.norm(base):
   p+=delta
   damp=max(1e-9,damp*.5)
   if np.linalg.norm(delta)<1e-5:break
  else:damp*=4
 return p
def export(p,n):
 o,d,x,y=basis(p)
 return dict(position=o.tolist(),direction=d.tolist(),up=y.tolist(),fov=float(2*np.rad2deg(np.arctan(375/p[-1]))),width=1000,height=750,crop=cameras[n][-1])
def ray(p,q):
 o,d,x,y=basis(p); v=(q[0]-500)*x-(q[1]-375)*y-p[-1]*d
 return o,v/np.linalg.norm(v)
def triang(ps,uv):
 # Orthogonal least-squares intersection of backprojected rays
 A=np.zeros((3,3));B=np.zeros(3);vs=[]
 for n,q in uv.items():
  o,v=ray(ps[n],q)
  M=np.eye(3)-np.outer(v,v)
  A+=M;B+=M@o;vs.append(v)
 angle=np.degrees(np.arccos(np.clip(np.min(np.abs(np.array(vs)@np.array(vs).T)),0,1)))
 return np.linalg.solve(A,B),angle
def rounded(x):
 return np.asarray(x).round(3).tolist()
def dump(fn,obj):
 (BASE/fn).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def rms(vals):
 return float(np.sqrt(np.sum(np.square(vals))/len(vals)))
def dimensions(x):
 top=(x['badgeTopBack']+x['badgeTopFront'])*.5
 foot=(x['badgeFootBack']+x['badgeFootFront'])*.5
 return {
  'slot_half_span':(x['slotR'][0]-x['slotL'][0])/2,
  'slot_depth_disagreement':x['slotR'][2]-x['slotL'][2],
  'slot_center_y':(x['slotR'][1]+x['slotL'][1])/2,
  'port_height_L':x['portL_upper'][1]-x['portL_lower'][1],
  'port_height_R':x['portR_upper'][1]-x['portR_lower'][1],
  'port_half_span_upper':(x['portR_upper'][0]-x['portL_upper'][0])/2,
  'badge_x_overhang':top[0]-foot[0],
  'badge_return_z':x['badgeFootBack'][2]-x['badgeTopBack'][2],
  'badge_visible_drop':top[1]-foot[1],
  'badge_depth':x['badgeTopFront'][2]-x['badgeTopBack'][2],
  'groove_pitch':(x['grooveFront'][2]-x['grooveBack'][2])/3,
  'screw_pitch_y':x['upperScrew'][1]-x['lowerScrew'][1],
  'screw_offset_z':x['upperScrew'][2]-x['lowerScrew'][2]
 }
def analyze(ps):
 targets={k:v for k,v in obs.items() if v['role']=='T'}
 def measure(cams,noise=None):
  def position(mark):
   uv=mark['uv']
   if noise is not None:
    uv={n:xy+noise.normal(0,1.5,size=2) for n,xy in uv.items()}
   return triang(cams,uv)[0]
  return dimensions({k:position(mark) for k,mark in targets.items()})
 measured=measure(ps)
 # Leave out one control observation, then refit only that camera. Checks
 # stay out of every solve. This isolates dependence on each control.
 by_camera={}
 leaveout=[]
 for n,p in ps.items():
  stats={}
  for role in 'AHT':
   err={k:project(p,np.array(v['model']))-v['uv'][n] for k,v in obs.items() if n in v['uv'] and v['role']==role}
   stats[role]=dict(count=len(err),rms_px=rounded(rms(list(err.values()))),residuals_px={k:rounded(e) for k,e in err.items()})
   if role=='A':
    for key in err:
     others={k:v for k,v in obs.items() if k!=key}
     leaveout.append(measure({**ps,n:params(n,others)}))
  by_camera[n]=dict(source=cameras[n][0]+'.jpg',focal_px=rounded(p[-1]),**stats)
 noise=np.random.default_rng(238)
 samples=[measure(ps,noise) for _ in range(250)]
 metrics={}
 for k,x in measured.items():
  metrics[k]={'mm':rounded(x),
   'omit_one_control_min_max_mm':rounded([min(s[k] for s in leaveout),max(s[k] for s in leaveout)]),
   'pixel_noise_sigma_mm':rounded(np.std([s[k] for s in samples],ddof=1))}
  print(k,metrics[k])
 # Predict a third image using two other photographs of each target.
 # Predictions are distinct from the all-view reconstruction in points.json.
 validation={}
 for key,hold in [('upperScrew','side-left'),('lowerScrew','side-left'),('middleScrew','side-left'),
                  ('badgeTopBack','side-lit'),('badgeTopFront','side-lit')]:
  mark=targets[key]
  uv={n:q for n,q in mark['uv'].items() if n!=hold}
  pt,angle=triang(ps,uv)
  residual=project(ps[hold],pt)-mark['uv'][hold]
  validation[key]=dict(test_view=hold,source_views=list(uv),angle_deg=rounded(angle),
       residual_px=rounded(residual),distance_px=rounded(np.linalg.norm(residual)))
 # Perturb the EXIF-based prior; no changes to the exported poses.
 variants=[measure({n:params(n,obs,F*r) for n in ps}) for r in (.95,1.05)]
 for k in metrics:
  metrics[k]['focal_prior_minus_plus_5_percent_mm']=rounded([m[k] for m in variants])
 return dict(cameras=by_camera,measurements=metrics,third_view_prediction=validation)
def main():
 ps={n:params(n,obs) for n in cameras}
 survey={}
 for n,p in ps.items():
  print(n,p.round(3))
  for role in 'AH':
   errs={k:project(p,np.array(v['model']))-v['uv'][n] for k,v in obs.items() if n in v['uv'] and v['role']==role}
   print(role,len(errs),round(rms(list(errs.values())),2),' '.join(k+str(e.round(1).tolist()) for k,e in errs.items()))
 for k,v in obs.items():
  if v['role']!='T':continue
  pt,angle=triang(ps,v['uv'])
  residual={n:project(ps[n],pt)-uv for n,uv in v['uv'].items()}
  print(k,pt.round(2),'delta',(pt-v['model']).round(2),round(angle,1),round(rms(list(residual.values())),2))
  survey[k]=dict(xyz=rounded(pt),delta=rounded(pt-v['model']),angle_deg=rounded(angle),residual={n:rounded(e) for n,e in residual.items()})
 dump('cameras.json',{n:export(p,n) for n,p in ps.items()})
 dump('points.json',survey)
 dump('checks.json',analyze(ps))
if __name__=='__main__':main()