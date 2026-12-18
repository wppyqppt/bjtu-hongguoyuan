import sys,os
sys.path.insert(0,os.getcwd())
from interiors import *
s=bpy.context.scene
lighting(s,True);config(s,8,100);palette();library();classroom()
if 'theatre' in globals():theatre()
if 'rail' in globals():rail()
if 'studio' in globals():studio()
s.frame_set(900)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/_archive/indoor.blend',compress=True)
print(len(s.objects),len(s.timeline_markers))
