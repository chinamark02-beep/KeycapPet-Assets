"""Measure exported, assembled meshes with the survey's frozen 1000x750 cameras.
Pass one or two JSON files from extract.cjs and --output <file>.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
sys.dont_write_bytecode=True
from survey import obs, rms

BASE=Path(__file__).resolve().parent
CAMERAS=BASE/'cameras.json'
cams=json.loads(CAMERAS.read_text(encoding='utf8'))
# Additional external edge marks, picked on the uncropped owner's top
# photo. They do not occur among the camera controls or triangulation targets.
marks={key:point['uv'] for key,point in obs.items()}
marks['badgeRightBack']={'owner-deck':[249.7,254.4]}
marks['badgeRightFront']={'owner-deck':[248.9,279.6]}

def project(c,xyz):
    d=np.array(c['direction'])
    up=np.array(c['up'])
    right=np.cross(up,d)
    rel=xyz-np.asarray(c['position'])
    assert rel@d<0
    f=c['height']/2/np.tan(np.radians(c['fov']/2))
    return [c['width']/2,c['height']/2]+f*np.array([rel@right,-rel@up])/(-rel@d)

def arc_fit(u):
    # Outer face of the front wall. Fit its two semicircular cutouts
    # separately, without prescribing a radius, centreline, or symmetry.
    assert len(u)>=5, 'Insufficient arc samples'
    offset=u.mean(0)
    x,y,z=(u-offset).T
    mat=np.stack([2*x,2*y,np.ones_like(x)],axis=1)
    a,b,t=np.linalg.lstsq(mat,x*x+y*y,rcond=None)[0]
    radius=float(np.sqrt(t+a*a+b*b))
    error=float(np.max(np.abs(np.hypot(x-a,y-b)-radius)))
    if error>.065 or not .4<radius<4:
        raise ValueError('End contour is not a single semicircle: inspect selection')
    return offset+[a,b,0],dict(sample_count=len(u),radius_mm=radius,max_fit_error_mm=error)

def extract(path):
    d=json.loads(Path(path).read_text(encoding='utf8'))
    def parts(s):
        return [np.array(m['vertices']) for m in d['meshes'] if s in m['name']]
    front,=parts('Front wall, two')
    badge,=parts('Machined top badge')
    pts={}
    metrics={}
    audit={}
    for suffix,sign in [('L',-1),('R',1)]:
        arc=front[(front[:,2]>front[:,2].max()-.001)&
                  (front[:,0]*sign>90)&(front[:,0]*sign<120)&
                  (front[:,1]>-12)&(front[:,1]<-4)]
        key='slot'+suffix
        pts[key],audit[key]=arc_fit(arc)
    metrics['slot_half_span']=(pts['slotR'][0]-pts['slotL'][0])*.5
    metrics['slot_center_y']=(pts['slotL'][1]+pts['slotR'][1])*.5
    # Endpoints of the straight horizontal lips. Exclude the inner sloping
    # tangent where image picks were on the curved fillet, not on the flat.
    for sign,side in [(-1,'L'),(1,'R')]:
        port=front[(front[:,2]>front[:,2].max()-.001)&(front[:,0]*sign>120)&
                   (front[:,0]*sign<144)&(front[:,1]>-12)&(front[:,1]<-2)]
        for label,f in [('upper',np.max),('lower',np.min)]:
            edge=port[abs(port[:,1]-f(port[:,1]))<.0001]
            assert len(edge)>=2 and np.ptp(edge[:,0])>8
            pts['port'+side+'_'+label]=edge[np.argmax(sign*edge[:,0])]
            if side=='R' and label=='lower':
                pts['portR_inner']=edge[np.argmin(sign*edge[:,0])]
        metrics['port_height_'+side]=pts['port'+side+'_upper'][1]-pts['port'+side+'_lower'][1]
    metrics['port_half_span_upper']=(pts['portR_upper'][0]-pts['portL_upper'][0])*.5
    # A tangent intersection is measured on the uppermost flat only.
    # The vertical side and buried end of the badge must not contribute.
    top=badge[badge[:,1]>badge[:,1].max()-.001]
    assert np.ptp(top[:,0])>40 and np.ptp(top[:,2])>6
    for label,x in [('Top',top[:,0].min()),('Right',top[:,0].max())]:
        cap=top[abs(top[:,0]-x)<1.]
        assert np.ptp(cap[:,2])>6
        for edge,f in [('Back',np.min),('Front',np.max)]:
            pts['badge'+label+edge]=np.array([x,top[:,1].max(),f(cap[:,2])])
    metrics['badge_depth']=pts['badgeTopFront'][2]-pts['badgeTopBack'][2]
    metrics['badge_flat_span']=pts['badgeRightFront'][0]-pts['badgeTopFront'][0]
    # Use the highest circular ring just before the broached socket.
    # It is shared by all builds, independent of the shape of the outer cut.
    for side in ('Left','Right'):
        screws=parts(side+' turned dome of recessed socket screw')
        assert len(screws)==3
        for m in screws:
            assert m.shape==(648,3), 'Reidentify the turned rings after a topology change'
            rings=m.reshape(9,72,3)
            circle=rings[-2]
            center=circle.mean(0)
            radii=np.linalg.norm(circle-center,axis=1)
            assert np.std(radii)<.005 and radii.mean()>.4
            key='middleScrew' if center[2]<0 else ('upperScrew' if center[1]>-8 else 'lowerScrew')
            if side=='Right':
                if key!='lowerScrew': continue
                key='lowerScrewR'
            pts[key]=center
            audit[key]=dict(sample_count=len(circle),ring_radius_mm=np.mean(radii),sigma_mm=np.std(radii))
    metrics['screw_pitch_y']=pts['upperScrew'][1]-pts['lowerScrew'][1]
    metrics['screw_offset_z']=pts['upperScrew'][2]-pts['lowerScrew'][2]
    # End of the foremost upper edge of each shoulder, before the dogleg.
    for m in parts('Stepped end wing'):
        edge=m[m[:,2]>m[:,2].max()-.001]
        edge=edge[edge[:,1]>edge[:,1].max()-.001]
        key='wingBreakL' if m[:,0].mean()<0 else 'wingBreakR'
        pts[key]=edge[np.argmax(abs(edge[:,0]))]
    groups={'slot':['slotL','slotR'],'badge_left':['badgeTopBack','badgeTopFront'],
            'badge_right_check':['badgeRightBack','badgeRightFront'],
            'ports':['portL_upper','portL_lower','portR_upper','portR_lower','portR_inner'],
            'screw_centres':['upperScrew','lowerScrew','middleScrew'],
            'front_pair':['upperScrew','lowerScrew'],
            'screw_oblique_diagnostic':['upperScrew','lowerScrew','middleScrew'],
            'screw_right_check':['lowerScrewR'],
            'wing_check':['wingBreakL','wingBreakR']}
    reports={}
    for g,keys in groups.items():
        errors=[]
        values={}
        for k in keys:
            uv={}
            for n,q in marks[k].items():
                # In the steep Esc shot the face is partly occluded. The
                # mark is closer to the lip centre. Keep it separate.
                if g in {'screw_centres','front_pair'} and n=='esc': continue
                if g=='screw_oblique_diagnostic' and n!='esc': continue
                pred=project(cams[n],pts[k])
                err=pred-q
                uv[n]=dict(observed=q,projected=pred.tolist(),delta=err.tolist(),norm_px=np.linalg.norm(err))
                errors.append(err)
            values[k]=dict(local_mm=pts[k].tolist(),views=uv)
        reports[g]=dict(count=len(errors),rms_px=rms(errors),marks=values)
    return dict(html_sha256=d['sha256'],metrics_mm=metrics,groups=reports,contour_audit=audit)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('files',nargs='+')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    assert 1<=len(args.files)<=2
    result={'sensor_px':[1000,750],'camera_sha256':hashlib.sha256(CAMERAS.read_bytes()).hexdigest()}
    for label,path in zip(('A','B'),args.files):
        value=extract(path)
        result[label]=value
        print(label,'mm',{k:round(float(v),3) for k,v in value['metrics_mm'].items()})
        print(label,'RMS px',{k:round(v['rms_px'],3) for k,v in value['groups'].items()})
    if len(args.files)==2:
        # Keep view-specific regressions even when a group improves on average.
        pairs={}
        for name,a in result['A']['groups'].items():
            b=result['B']['groups'][name]
            changes={}
            for key,mark in a['marks'].items():
                for view,image in mark['views'].items():
                    new=b['marks'][key]['views'][view]
                    assert image['observed']==new['observed']
                    changes[f'{key}/{view}']=new['norm_px']-image['norm_px']
            assert len(changes)==a['count']==b['count']
            pairs[name]=dict(rms_delta_px=b['rms_px']-a['rms_px'],
                             change_in_norm_px=changes)
        result['B_minus_A']=pairs
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')
if __name__=='__main__':
    main()