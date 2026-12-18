import bpy,sys,os,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as ndc
R=Path.cwd();sys.path.insert(0,str(R))
from edit import shots
s=next(z for z in bpy.data.scenes if z.name.startswith('01 '))
bpy.context.window.scene=s
y=bpy.data.objects['外壳 · 逸夫教学楼 & 研究生院'];g=bpy.data.objects['外壳 · 北京交通大学综合体育馆']
for k in [1,7,8,13,15,16,34,36,37,39,45]:
 for f in [shots[k]['start'],shots[k]['end']]:
  s.frame_set(f);c=s.camera
  print(k,f,tuple(round(i,2) for i in c.location),tuple(round(i,2) for i in y.matrix_world.inverted()@c.location) if k==13 else '',c.data.lens,s.cycles.samples,end=' ')
  for o in (y,g):
   pts=[ndc(s,c,o.matrix_world@Vector(v)) for v in o.bound_box]
   print(' '.join(str(int(t([p[i] for p in pts])*100)) for i in (0,1) for t in (min,max)),end=' / ')
  print()
for z in bpy.data.scenes:print(z.name,z.frame_current, z.camera and z.camera.name)
print('DOF',c.data.dof.use_dof)
