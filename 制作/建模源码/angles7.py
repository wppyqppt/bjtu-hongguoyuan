import os,sys,time
sys.path.insert(0,os.getcwd())
from photo import *
from camera import shot
from edit import shots
s=bpy.context.scene
config(s,2,26);s.cycles.device='CPU'
mark=next(m for m in s.timeline_markers if m.frame==529);s.timeline_markers.remove(mark)
for i,data in enumerate([
    [[-146,-160,67],[-52,-131,66],[-126,-48,12],[-47,-29,12],17.9,8],
    [[-146,-140,44],[-44,-108,42],[-153,-51,11],[5,-25,9],22,8],
    [[-191,-119,33],[-59,-90,29],[-142,-50,16],[14,-18,10],24,8]
]):
    c=shot(7,*data,bow=3.6);s.camera=c
    for f in [529,552,565,577,600]:
        s.frame_set(f);s.render.filepath=ROOT+f'/previews/opt{i:02}_{f:04}.png'
        bpy.ops.render.render(write_still=True)
    s.timeline_markers.remove(next(m for m in s.timeline_markers if m.frame==529))
