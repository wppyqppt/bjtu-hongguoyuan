import bpy,json,sys,os,math
from mathutils import Vector
from pathlib import Path
R=Path.cwd();D=R/'_archive/flight';s=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
bpy.context.window.scene=s
path=json.load(open('flight/path.json'))
s.frame_set(408);base=s.camera
c=base.copy();c.data=base.data.copy();base.users_collection[0].objects.link(c);c.name='05–07 · 思源楼至图书馆 · 连续航拍'
c.animation_data_clear();c.data.animation_data_clear()
for t in s.timeline_markers:
 if t.frame in (457,529):t.camera=c
m=s.timeline_markers.new('升空 · 进入连续轨迹',frame=409);m.camera=c
for i in range(408,603):
 x,y,z,rx,rz,lens,dist,sh=path[str(i)]
 c.location=x,y,z;c.rotation_euler=(rx,0,rz);c.data.lens=lens;c.data.dof.focus_distance=dist
 for key in ('location','rotation_euler'):c.keyframe_insert(key,frame=i)
 for key in ('lens','dof.focus_distance'):c.data.keyframe_insert(key,frame=i)
 if 409<=i<=600:
  s.render.motion_blur_shutter=sh;s.keyframe_insert('render.motion_blur_shutter',frame=i)
s.frame_set(499)
assert s.camera==c
if os.getenv('BUILD'):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'航拍摄影.blend'),relative_remap=True,compress=True)
 print('OK CAMERA')
