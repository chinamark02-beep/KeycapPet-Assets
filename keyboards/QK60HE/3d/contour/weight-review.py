"""Overlay both CAD lips in a single plane. Run from the project root with
python 3d/contour/weight-review.py work/qk-c/weight. Requires OpenCV and OCP.
The metric is the distance to the nearest intensity edge in the fitted image.
A bevel, reflection or occluding side wall can be closer than the actual lip.
No part of this test implies an independently measured machining tolerance.
"""
import base64
from pathlib import Path
import json, sys, importlib.util
import numpy as np
import cv2 as cv
from weight import traced_edges, _curves, _offset

here = Path(__file__).resolve().parent
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
data = json.loads((here / "weight-lines.json").read_text(encoding="utf8"))
scale = data["pxPerMm"]
origin = complex(*data["planeOrigin"])
width, height = scale * 208, scale * 39
image = cv.rotate(cv.imread(str(here / data["source"])), cv.ROTATE_90_CLOCKWISE)
H = cv.getPerspectiveTransform(np.float32(data["sourceCorners"]), np.float32(data["planeCorners"]))
M = np.array([[scale,0,-scale*origin.real],[0,scale,-scale*origin.imag],[0,0,1.]]) @ H
photo = cv.warpPerspective(image,M,(width,height))
ref = cv.GaussianBlur(cv.cvtColor(photo,cv.COLOR_BGR2GRAY),(5,5),1)
edge = cv.Canny(ref,30,85)
distance = cv.distanceTransform(255-edge,cv.DIST_L2,cv.DIST_MASK_PRECISE)

def baseline():
    source = importlib.util.spec_from_file_location("previous", here.parent/"hybrid"/"weight.py")
    old = importlib.util.module_from_spec(source)
    source.loader.exec_module(old)
    logo = json.loads((old.MODEL/"weight-stencil.json").read_text(encoding="utf8"))
    for item in old.WINDOWS[:2]:
        yield _curves(item,1,0,0), .185
    for item in logo:
        yield _curves(item,.0995,82.2,33.14), .092
    for item in old.WINDOWS[2:]:
        yield _curves(item,1,0,0), .185

def plate(curves):
    lines,points=[],[]
    for contour,offset in curves:
        points.append([])
        path=[]
        for segment,normals in zip(contour,_offset(contour)):
            pts = scale * (np.asarray(segment) + offset*np.asarray(normals) - origin)
            coord = lambda p: f"{p.real:.4f} {p.imag:.4f}"
            if not path:
                path.append('M'+coord(pts[0]))
            path.append({2:'L',3:'Q',4:'C'}[len(pts)]+' '.join(map(coord,pts[1:])))
            n = max(2,int(np.ceil(np.abs(np.diff(pts)).sum()*4)))
            t = np.linspace(0,1,n,endpoint=False)
            vals = pts[:,None]
            while len(vals)>1:
                vals=(1-t)*vals[:-1]+t*vals[1:]
            points[-1].extend(vals[0])
        lines.append('<path d="'+' '.join(path)+' Z"/>')
    return '\n'.join(lines),points

def edge_fit(points):
    # Resample by arc length at 1 rectified pixel. Exclude the inner plane:
    # only the mouth of each cutter is traced, not the bottom of the bevel.
    errors=[]
    for contour in points:
        a=np.array(contour+[contour[0]])
        arc=np.r_[0,np.abs(np.diff(a)).cumsum()]
        pixels=np.interp(np.arange(0,arc[-1]),arc,a)
        ds=cv.remap(distance,pixels.real.astype('float32'),pixels.imag.astype('float32'),cv.INTER_LINEAR)
        errors.append(ds.flatten())
    def summary(values):
        d=np.hstack(values)
        return dict(n=len(d),median=round(float(np.median(d)),3),p90=round(float(np.percentile(d,90)),3))
    return dict(all=summary(errors),lettering=summary(errors[2:16]),left=summary(errors[:2]),right=summary(errors[16:]))

before,b=plate(baseline())
after,c=plate((curves,0) for curves,_ in traced_edges())
report=dict(description=__doc__,pixelsPerMm=scale,B=edge_fit(b),C=edge_fit(c))
print(report)
(out/"edge-fit.json").write_text(json.dumps(report,indent=2),encoding="utf8")
frame='<rect x="16.94" y="53.9" width="2876.02" height="435.82" rx="51.1"/>'
view=f'viewBox="0 0 {width} {height}"'
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="208mm" height="39mm" {view}><g fill="none" stroke="#14282b" stroke-width=".98">{frame}{after}</g></svg>'
(out/"weight-cut.svg").write_text(svg,encoding="utf8")
src=base64.b64encode(cv.imencode('.png',photo)[1]).decode('ascii')
def row(name,subtitle,top,color,lines='',show=True):
    photo_use='<use href="#photo"/>' if show else ''
    return f"""<g transform="translate(48 {top})">
    <text x="0" y="0" font-size="30" font-weight="600" fill="{color}">{name}</text>
    <text x="340" y="0" font-size="23" fill="#66777a">{subtitle}</text>
    <g transform="translate(0 24)">{photo_use}<g fill="none" stroke="{color}" stroke-width="1.8">{lines}</g></g></g>"""

doc=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width+96}" height="2050" viewBox="0 0 {width+96} 2050">
<defs><image id="photo" href="data:image/png;base64,{src}" width="{width}" height="{height}"/></defs>
<rect width="100%" height="100%" fill="#fcfcfa"/>
<g font-family="Microsoft YaHei,Arial,sans-serif">
<text x="48" y="70" font-weight="700" font-size="43" fill="#153739">QK60 HE　/　底面配重</text>
<text x="880" y="70" font-size="26" fill="#425963">按机主实拍配准　　·　　对照 14 处字标镂空和 4 处端窗　　·　　镜面反射与孔壁投影不参与描线</text>
{row('01　原图与 B 版','将上一版切口投回机主原图，观察字标底缘、圆形斜杠及两端的圆角。',140,'#d4541c',before)}
{row('02　原图与 C 版','沿面板开口外唇描线。背板反射、内壁阴影和外唇之间存在视差。',775,'#00899b',after)}
{row('03　C 版轮廓','线稿中的每条封闭路径分别生成一个切口。仅供建模校准。',1410,'#153739',frame+after,False)}
</g></svg>"""
(out/"weight-proof.svg").write_text(doc,encoding="utf8")

# The generated underside is flipped relative to the direct underside view.
# Undo the actual source homography, crop and padding; never fit to the stencil.
ink_root = out.parent
spec = ink_root/"source.json"
if spec.is_file() and (ink_root/"ink/under.jpg").exists():
    projection = json.loads((ink_root/"projection.json").read_text(encoding='utf8'))
    targets=json.loads(spec.read_text(encoding="utf8"))
    rotation=np.array([[0,-1,image.shape[1]-1],[1,0,0],[0,0,1]],float)
    for tag in ("under","logo"):
        ink_file = ink_root/f"ink/{tag}.jpg"
        if not ink_file.exists():
            continue
        item=targets[tag]
        art=cv.imread(str(ink_file))
        hh,ww=cv.imread(str(ink_root/f"refs/{tag}.png")).shape[:2]
        rx,ry=ww/art.shape[1],hh/art.shape[0]
        dx,dy=item["padding"]
        x,y=(item.get("crop") or [0,0])[:2]
        from_canvas=np.array([[rx,0,x-dx+.5*(rx-1)],[0,ry,y-dy+.5*(ry-1)],[0,0,1.]])
        register=M@rotation@np.linalg.inv(np.array(projection["H"]))@from_canvas
        art=cv.warpPerspective(art,register,(width,height),borderValue=(255,255,255))
        src=base64.b64encode(cv.imencode(".png",art)[1]).decode('ascii')
        ink_svg=f"""<svg xmlns="http://www.w3.org/2000/svg" {view} width="{width}" height="{height}">
        <image href="data:image/png;base64,{src}" width="{width}" height="{height}"/>
        <g fill="none" stroke="#e53348" stroke-width="1.25">{after}</g></svg>"""
        (out/f"weight-{tag}-registration.svg").write_text(ink_svg,encoding="utf8")
