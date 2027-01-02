"""Cycles passes from Matrix-MY2K1999. See README.md for commands."""
import sys,struct,hashlib,json,math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix

dest,job,*poses=sys.argv[sys.argv.index('--')+1:]
# Blender forwards Cycles device arguments after our optional view list.
if '--cycles-device' in poses:poses=poses[:poses.index('--cycles-device')]
root=Path(dest)
s=bpy.context.scene
name=Path(bpy.data.filepath).stem
digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert name in ['M23']
keys=sorted((o for o in s.objects if o.get('code')),key=lambda o:o['code'])
assert len(keys)==78
rest=[k.matrix_basis.copy() for k in keys]
index={o:i for i,o in enumerate(keys,1)}
base=[o for o in keys[0].parent.children_recursive if o.type=='MESH' and o not in index and o.visible_camera and not o.hide_render]
assert len(base)==309,len(base)
W,H=1680,720
s.render.resolution_x=W
s.render.resolution_y=H
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.render.use_persistent_data=True
s.cycles.device='CPU'
prefs=bpy.context.preferences.addons['cycles'].preferences
for api in ('OPTIX','CUDA'):
    try:
        prefs.compute_device_type=api
        prefs.get_devices()
        for dev in prefs.devices:dev.use=dev.type==api
        if any(dev.use for dev in prefs.devices):
            s.cycles.device='GPU'
            s.cycles.denoising_use_gpu=True
            break
    except Exception:pass
s.cycles.use_animated_seed=False
s.cycles.denoiser='OPENIMAGEDENOISE'
# Studio exports animate the film background. Rendering reevaluates the
# animation even after setting the property in Python. Keep the camera
# markers and animated light objects but unlink the scene's film action.
if s.animation_data:
    assert all(c.data_path=='render.film_transparent' for c in s.animation_data.action.fcurves)
    s.animation_data_clear()


def select(view):
    s.frame_set(s.timeline_markers[view].frame)
    assert s.camera.name==view
    s.render.film_transparent=True
    bpy.context.view_layer.update()
    d=root/view
    d.mkdir(exist_ok=True,parents=True)
    return d

def dump(view):
    d=select(view)
    cam=s.camera
    P=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=W,y=H)
    V=cam.matrix_world.inverted()
    # Keep near/far precision around the board for perspective subpixel tests.
    clip=cam.data.clip_start
    cam.data.clip_start=100
    bpy.context.view_layer.update()
    tight=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=W,y=H)
    cam.data.clip_start=clip
    assert abs(tight[0][0]-P[0][0])<1e-5
    M=np.array(tight@V)
    info=dict(sha256=digest,view=view,keys=[o['code'] for o in keys],width=W,height=H,travel=3.6,
              camera=np.array(cam.matrix_world).tolist(),projection=np.array(P).tolist())
    if view=='left':
        mat=cam.matrix_world.to_3x3()
        n=mat.col[2]
        a=math.atan2(n.x,-n.y)
        from mathutils import Vector
        v=Vector((math.cos(a),math.sin(a),0))
        info['angles']=list(map(math.degrees,(a,math.asin(n.z),math.atan2(mat.col[0].dot(n.cross(v)),mat.col[0].dot(v)))))
    # Never relabel previous case/cap shots with a new blend digest on resume.
    if (d/'camera.json').is_file() and json.loads((d/'camera.json').read_text())!=info:
        raise ValueError(f'Capture changed. Use a fresh cache instead of {d}')
    (d/'zfar.txt').write_text(str(-tight[2][2] if cam.data.type=='PERSP' else 0))
    def proj(points):
        q=points@M.T
        q=q[:,:3]/q[:,3:]
        q[:,0]=(q[:,0]+1)*W/2
        q[:,1]=(1-q[:,1])*H/2
        return q
    with (d/'geom.bin').open('wb') as stream:
        stream.write(struct.pack('<3i',W,H,len(base)+len(index)))
        for o in base+list(index):
            mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            mesh.calc_loop_triangles()
            n=len(mesh.vertices)
            v=np.empty(n*3,'f')
            mesh.vertices.foreach_get('co',v)
            xyz=np.column_stack((v.reshape(-1,3),np.ones(n)))@np.array(o.matrix_world).T
            up=proj(xyz)
            if o in index:
                xyz[:,:3]-=np.array(o.matrix_world.col[2])[:3]*info['travel']
            faces=np.empty(len(mesh.loop_triangles)*3,dtype='<i4')
            mesh.loop_triangles.foreach_get('vertices',faces)
            stream.write(struct.pack('<4i',index.get(o,0),1,n,len(faces)//3))
            np.column_stack((up,proj(xyz))).astype('<f4').tofile(stream)
            faces.tofile(stream)
    (d/'camera.json').write_text(json.dumps(info))
    print('PROJECTED',name,view,flush=True)

def render(d,stem,samples):
    target=d/(stem+'.png')
    if target.is_file():
        image=bpy.data.images.load(str(target),check_existing=False)
        valid=tuple(image.size)==(W,H) and image.pixels[3]==0
        bpy.data.images.remove(image)
        if valid:return
    s.cycles.samples=samples
    s.render.filepath=str(d/(stem+'.partial.png'))
    bpy.ops.render.render(write_still=True)
    Path(s.render.filepath).replace(target)
    print('SHOT',name,d.name,stem,flush=True)

views=poses or ['left','typing','front','top','rear']
if job in ('plates','cases'):
    if job=='plates':
        for v in views:dump(v)
    for o in index:o.visible_camera=False
    for v in views:
        d=select(v)
        assert json.loads((d/'camera.json').read_text())['sha256']==digest
        render(d,'case',32)
elif job=='caps':
    for o in base:o.visible_camera=False
    for v in views:
        d=select(v)
        assert json.loads((d/'camera.json').read_text())['sha256']==digest
        for item in json.loads((d/'groups.json').read_text()):
            included=set(item['members'])
            for o,i in index.items():o.visible_camera=i in included
            for i,k in enumerate(keys,1):
                k.matrix_basis=rest[i-1]@Matrix.Translation((0,0,-3.6*item['pose']/6 if i in included else 0))
            bpy.context.view_layer.update()
            render(d,item['name'],item['samples'])
else:raise ValueError(job)
