import os,sys,time
sys.path.insert(0,os.getcwd())
from photo import *
from camera import shot
from edit import shots
s=bpy.context.scene
config(s,2,22);s.cycles.device='CPU'
mark=next(m for m in s.timeline_markers if m.frame==529);s.timeline_markers.remove(mark)
for i,data in enumerate([
    [[-194,-109,24],[-32,-53,22],[-174,-35,23],[28,9,13],19.4,8],
    [[-189,-105,37],[-46,-60,37],[-171,-48,17],[19,11,12],18.5,8]
],3):
    c=shot(7,*data,bow=3.6);s.camera=c
    for f in [529,552,565,577,600]:
        s.frame_set(f);s.render.filepath=ROOT+f'/previews/opt{i:02}_{f:04}.png'
        bpy.ops.render.render(write_still=True)
    s.timeline_markers.remove(next(m for m in s.timeline_markers if m.frame==529))
