import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd()
s=next(z for z in bpy.data.scenes if z.name.startswith('04 '))
assert len(s.timeline_markers)==26 and s.frame_end==2160
bpy.context.window.scene=s
assert len(s.sequence_editor.strips)==35
for v in s.sequence_editor.strips:
 if v.type=='MOVIE':
  path=Path(bpy.path.abspath(v.filepath))
  assert path.exists()
  if path.parent.name=='素材':print(v.name,v.left_handle,v.right_handle,v.duration)
for i in [48,595,745,882,1490,1580,2066,2146]:
 s.frame_set(i)
 s.render.filepath=str(R/'_archive/revision'/f'confirm{i}.png')
 bpy.ops.render.render(write_still=True,scene=s.name)
print('OK')
