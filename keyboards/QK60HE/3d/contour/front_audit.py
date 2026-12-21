"""Make a local reference sheet from the calibrated marks and extracted C mesh.
Run python front_audit.py <mesh.json> from the workspace root."""
from pathlib import Path
from PIL import Image
from scipy.spatial import ConvexHull
import numpy as np
import base64, io, sys, json
from fit_front import HERE, cams, project

def make(path):
    mesh=json.loads(Path(path).read_text(encoding='utf8'))
    profile=json.loads((HERE/'front-profile.json').read_text(encoding='utf8'))
    points=np.array(next(m['vertices'] for m in mesh['meshes'] if m['name'].startswith('Front wall,')))
    pts=points[(points[:,2]>60.109)&(points[:,1]>-12)&(points[:,1]<-3)]
    side=pts[(pts[:,0]>120)&(pts[:,0]<144)]
    slot=pts[np.abs(pts[:,0])<120]
    def boundary(p):
        loop=p[ConvexHull(p[:,:2]).vertices]
        return np.vstack((loop,loop[0]))
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1080" width="1600" height="1080">',
         '<rect width="1600" height="1080" fill="#fafbf9"/>',
         '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#183633">']
    def label(x,y,text,size=23,bold=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}">{text}</text>')
    def plot(src,box,xy,scale,paths,marks=()):
        u,v,r,b=box; x,y=xy; ww=(r-u)*scale; hh=(b-v)*scale
        buf=io.BytesIO()
        Image.open(src).crop(box).save(buf,'PNG')
        uri=base64.b64encode(buf.getvalue()).decode('ascii')
        out.append(f'<svg x="{x}" y="{y}" width="{ww}" height="{hh}" viewBox="{u} {v} {r-u} {b-v}" overflow="hidden">')
        out.append(f'<image x="{u}" y="{v}" width="{r-u}" height="{b-v}" href="data:image/png;base64,{uri}"/>')
        for line in paths:
            coords=' '.join(f'{i:.2f},{j:.2f}' for i,j in line)
            out.append(f'<polyline points="{coords}" stroke="#008c84" stroke-width="{2.1/scale}" fill="none"/>')
        for i,j in marks:
            out.append(f'<circle cx="{i}" cy="{j}" r="{5.3/scale}" stroke="#df5e33" stroke-width="{2.2/scale}" fill="none"/>')
        out.append('</svg>')
    label(50,60,'QK60 HE    /    C 版前梁与前角',37,700)
    label(50,103,'绿色为检测到的线稿笔画或模型投影，橙色为实拍标点。各图保持原始宽高比。',22)
    x,z,a,d=profile['junctionAndBend']
    for tag,i,title,crop,deck,s in [
            ('LF',50,'左前  ·  Ctrl',(490,2540,930,2740),(116,2320,336,2420),-1),
            ('RF',830,'右前  ·  Fn',(3840,2540,4280,2740),(3590,2375,3810,2475),1)]:
        src=profile['source'][tag]
        label(i,152,f"{title}    /    线稿中位角 {src['median']:.2f}°",23,600)
        crop=list(crop);crop[1]+=55;crop[3]+=55
        plot(Path(src['file']),crop,(i,171),1.6,[np.array(r['segment']).reshape(2,2) for r in src['strokes']])
        def uv(cam,line):
            return np.array([4.096*project(cams[cam],p) for p in line])
        deck=list(deck);deck[1]+=25;deck[3]+=25
        label(i,529,'同侧实拍    /    分件线外推交点',22,600)
        plot(HERE.parent.parent/'originals/owner/top.jpg',deck,(i,545),3.2,
            [uv('owner-deck',[(s*x,2.505,49.9),(s*x,2.505,57.5)]),
             uv('owner-deck',[(s*x,2.505,z),(s*a,2.505,d),(s*131,2.505,d)])],
             profile['observations4096'][str(s)]['owner-deck'])
    label(50,912,'前墙    /    长槽右端与短孔外口',23,600)
    plot(HERE.parent.parent/'originals/owner/front.jpg',(3210,1750,3930,1890),(50,925),1,
         [uv('owner-front',boundary(side)),uv('owner-front',boundary(slot))])
    label(830,945,'两侧共用一组切线与基准面。',22)
    label(830,986,'斜缝按 41.30° 拟合，三件各自保留细倒圆。',22)
    label(830,1027,'角度与投影用于外观核对，实物尺寸仍为估算。',22)
    out.append('</g></svg>')
    (HERE/'front-audit.svg').write_text(''.join(out),encoding='utf8')

if __name__=='__main__':
    make(sys.argv[1])
