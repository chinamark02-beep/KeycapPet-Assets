import sys,bpy
from pathlib import Path
d=Path(sys.argv[-1]).resolve()
out=Path(__file__).resolve().parents[6]
ims=sorted(d.glob('????.png'))
assert len(ims)==205
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.resolution_x=1440;s.render.resolution_y=720;s.render.resolution_percentage=100
s.frame_start=1;s.frame_end=len(ims);s.render.fps=24
s.view_settings.view_transform='Standard'
ed=s.sequence_editor_create()
im=ed.strips.new_image('Mk2',str(ims[0]),channel=1,frame_start=1)
for f in ims[1:]:im.elements.append(f.name)
im.frame_final_duration=len(ims)
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.ffmpeg.ffmpeg_preset='GOOD'
s.render.filepath=str(out/'QK100Mk2-03-Motion.mp4')
bpy.ops.render.render(animation=True)
