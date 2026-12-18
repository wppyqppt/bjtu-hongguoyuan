from pathlib import Path
import bpy,sys
from mathutils import Vector
R=Path.cwd();s=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
bpy.context.window.scene=s;s.frame_set(960)
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL'
for dev in p.get_devices_for_type('METAL'):dev.use=dev.type=='METAL'
s.cycles.device='GPU';s.render.engine='CYCLES';s.render.use_motion_blur=False;s.render.use_sequencer=False
s.render.resolution_percentage=100;s.render.resolution_x=1080;s.render.resolution_y=1600
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
m=bpy.data.objects['外壳 · 逸夫教学楼 & 研究生院'].matrix_world
c=s.camera;c.animation_data_clear();c.data.animation_data_clear()
c.location=m@Vector((-73,22,1.7));v=m@Vector((-53,9,11.9))-c.location
c.rotation_euler=v.to_track_quat('-Z','Y').to_euler();c.data.lens=23;c.data.dof.focus_distance=v.length
s.render.filepath=str(R/'_archive/revision/门厅核验.png')
bpy.ops.render.render(write_still=True,scene=s.name)
