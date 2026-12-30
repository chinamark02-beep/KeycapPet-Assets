"""Run from Blender on the packed model. After -- pass a new directory and optional image names."""
import bpy, math, sys, tempfile
from pathlib import Path
views = [["left","left",3834,128],
         ["top","top",4176,120],
         ["right","right",3638,112],
         ["low","low",3328,112],
         ["pad","pad",2635,128],
         ["legend","legend",2688,128],
         ["rear","rear",3471,104],
         ["badge","badge",2592,128],
         ["lower","bottom",3132,104]]
ctx=bpy.context
s=ctx.scene
b=bpy.data
s.frame_set(s.frame_current)
names={v[1] for v in views}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or set(args[1:])-names:
    raise ValueError('Expected an output folder and optionally '+', '.join(sorted(names)))
out=Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
selected=[v for v in views if len(args)==1 or v[1] in args[1:]]
for v in selected:
    if (out/(v[1]+'.png')).exists():
        raise FileExistsError('Choose a fresh destination, image already present: '+v[1])
device='CPU'
pref=ctx.preferences.addons['cycles'].preferences
try:
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in pref.devices):device='GPU'
except (TypeError,RuntimeError):
    pass
cams={o.name.split(' • ')[1]:o for o in s.objects if o.type=='CAMERA'}
def view(name,w,samples):
    c=cams[name]
    ctx.window.scene=s
    s.camera=c
    s.render.resolution_x=w
    s.render.resolution_y=round(w/c['aspect'])
    s.render.use_persistent_data=True
    s.render.filepath='//'+name+'.png'
    s.cycles.samples=samples
    s.cycles.device=device;s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.cycles.denoising_prefilter='ACCURATE'
    s.cycles.adaptive_threshold=.004 if samples>=80 else .012
    s.cycles.adaptive_min_samples=min(40,samples*2//3)
    ctx.view_layer.update()
def white(p,dst):
    # Composite in Blender after tone mapping. Retain the anti-aliased alpha.
    page=b.scenes.new('White seamless');ctx.window.scene=page
    page.render.use_stamp_filename=False
    page.render.engine='CYCLES';page.cycles.samples=1;page.cycles.use_denoising=False
    page.camera=s.camera;page.collection.objects.link(s.camera)
    page.render.resolution_x=s.render.resolution_x
    page.render.resolution_y=s.render.resolution_y
    page.render.resolution_percentage=100
    page.render.image_settings.file_format='PNG';page.render.image_settings.color_mode='RGB'
    page.render.image_settings.compression=18
    page.render.dither_intensity=0;page.view_settings.view_transform='Standard'
    page.use_nodes=True
    t=page.node_tree;t.nodes.clear()
    cap=t.nodes.new('CompositorNodeImage')
    img=b.images.load(str(p));cap.image=img
    img.colorspace_settings.name='sRGB';img.alpha_mode='STRAIGHT'
    white=t.nodes.new('CompositorNodeAlphaOver')
    white.inputs[1].default_value=(1,1,1,1)
    t.links.new(cap.outputs['Image'],white.inputs[2])
    t.links.new(white.outputs[0],t.nodes.new('CompositorNodeComposite').inputs[0])
    page.render.filepath=str(dst)
    bpy.ops.render.render(write_still=True,scene=page.name)
    ctx.window.scene=s
    b.scenes.remove(page);b.images.remove(img)
def shot(row):
    name,slug,w,sp=row
    view(name,w,sp)
    alpha=root/('alpha-'+slug+'.png')
    s.render.filepath=str(alpha)
    if name=='lower':
        plates=[ob for ob in s.objects if ob.name.startswith('Plinth') or ' / gradient' in ob.name]
        for ob in plates:ob.hide_render=True
        rig=[]
        for u,v,w,p,x,y,r in [(-131,58,-358,108000,134,246,26),(146,48,-286,38000,65,248,23),(12,300,-260,108000,420,115,0),(-5,65,-366,138000,527,349,0)]:
            li=b.lights.new('Underside softbox','AREA')
            li.energy=p;li.shape='RECTANGLE';li.size=x;li.size_y=y
            node=b.objects.new('Underside softbox',li);s.collection.objects.link(node);rig.append(node)
            node.location=(u,v,w);node.rotation_euler=(math.pi,0,math.radians(r))
    bpy.ops.render.render(write_still=True,scene=s.name)
    if name=='lower':
        for ob in plates:ob.hide_render=False
        for node in rig:b.objects.remove(node,do_unlink=True)
    white(alpha,out/(slug+'.png'))
    print('DONE',name,slug,flush=True)

with tempfile.TemporaryDirectory(prefix='neo108-',dir=out) as temp:
    root=Path(temp)
    for shot_info in selected:
        shot(shot_info)
