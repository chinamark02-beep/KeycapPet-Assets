import bpy,math,json,itertools
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
s.frame_set(s.frame_current)
bpy.context.view_layer.update()
root=Path(__file__).resolve().parent
caps={o['code']:o for o in s.objects if o.name.startswith('108 | ')}
seats={o.name.split(' | ')[1]:o for o in s.objects if o.name.startswith('Switch | ')}
plates=[o for o in s.objects if o.name.startswith('Plate  |')]
tops=next(o for o in s.objects if o.name.startswith('A  |'))
blue=bpy.data.materials['Anodized • Storm Blue']
a=math.radians(7)
V=Vector((0,math.cos(a),math.sin(a)))
U=Vector((1,0,0))
Z=Vector((0,-math.sin(a),math.cos(a)))
p=19.05
def bounds(ob):
    co=[ob.matrix_world @ v.co for v in ob.data.vertices]
    return [(min(pt[k] for pt in co),max(pt[k] for pt in co)) for k in range(3)]
b=bounds(tops)
print('Shell bounds',b)
pos=lambda k: caps[k].matrix_world.translation
def axes(k,j):return [(pos(k)-pos(j)).dot(v) for v in (U,V,Z)]
print('layout',len(caps), len(seats),len(plates),len({o['piece'] for o in caps.values()}))
assert len(caps)==108 and len(seats)==108 and set(caps)==set(seats) and len(plates)==10
assert all(o['kit']=='FBB-Geometry' for o in caps.values())
assert len(set(o['piece'] for o in caps.values()))==108
assert sum(1 for o in caps.values() if 'frontArtwork' in o)==45
seat=max((pos(k)-seats[k].matrix_world.translation-Z*.5).length for k in caps)
def clearance(i,j):
    x,y,_=axes(i,j)
    return max(abs(r)-.5*p*(caps[i][size]+caps[j][size]) for r,size in zip((x,y),('width_u','height_u')))
closest=min((clearance(i,j),i,j) for i,j in itertools.combinations(caps,2))
print('min nominal gap',closest,'max offset from seat',seat)
pad=max(abs(pos(k).x-x*p) for k,x in [('Numpad7',7.75),('NumpadEnter',10.75),('Extra4',10.75),('Numpad0',8.25),('NumLock',7.75)])
rows=max(abs(axes(i,j)[1]-step*p) for i,j,step in [('F1','Digit1',1.25),('NumLock','Numpad7',1),('Numpad7','Numpad1',2),('NumpadAdd','NumpadEnter',2),('PageDown','ArrowDown',3)])
ref=dict(azimuth=-31.78, elevation=49, roll=20)
main=s.objects['01 • left']
tilt=max(abs(u-v) for u,v in zip(main['angles_deg'],[ref[k] for k in ('azimuth','elevation','roll')]))
width=abs(b[0][1]-b[0][0]-436.5)
depth=abs(b[1][1]-b[1][0]-131.8)
overlap=max(0.,-closest[0])
m=dict(keys=len(caps),seat_mm=seat,overlap_mm=overlap,pad_mm=pad,rows_mm=rows,cam_deg=tilt,width_mm=width,depth_mm=depth,base_sRGB=blue['base_sRGB'],bounds=b,extras=[caps['Extra'+str(k)]['piece'] for k in range(1,5)])
print(m)
assert max(seat,overlap,pad,rows,tilt,width,depth)<.002
assert blue['base_sRGB']=='678598'
assert all(i.packed_file or i.source!='FILE' for i in bpy.data.images)
assert len([o for o in s.objects if o.type=='CAMERA'])==19
kit=root.parents[3]/'keycaps'/'FBB-Geometry'
pieces={k['id']:k for k in json.loads((kit/'kit.json').read_text(encoding='utf8'))['keys']}
data=[]
for code,obj in caps.items():
    rec=pieces[obj['piece']]
    assert (rec['w'],rec['h'])==(obj['width_u'],obj['height_u']),code
    assert bool(rec.get('frontArt'))==('frontArtwork' in obj),code
    for tag in ('art','frontArt'):
        if rec.get(tag):
            assert (kit/'2d'/rec[tag]).is_file(), (code,tag)
    x,y,z=pos(code)
    data.append(dict(code=code,cap=rec['id'],u=rec['w'],h=rec['h'],profile=rec['profile'],
        cad=obj['cad'],x=round(x,4),y=round(y,4),z=round(z,4),
        color=rec['color'],art=rec['art'],frontArt=rec.get('frontArt')))
data.sort(key=lambda k:(-k['y'],k['x']))
file=root/'keys.json'
if not file.exists():
    file.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
assert json.loads(file.read_text(encoding='utf8'))==data
print('Neo108: 108 distinct keycap IDs, 45 front legends, all art files verified')
