import bpy
from pathlib import Path
s=bpy.context.scene
sun=s.objects['秋阳 · 外景']
for ob in [s.world.node_tree,sun,sun.data]:
 a=ob.animation_data
 for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
  y=c.evaluate(528)
  assert abs(c.evaluate(601)-y)<1e-4
  for p in c.keyframe_points:
   if 529<=p.co.x<=600:
    p.co.y=y;p.handle_left.y=y;p.handle_right.y=y;p.interpolation='CONSTANT'
  c.update()
  assert all(abs(c.evaluate(i)-y)<.0001 for i in range(529,601))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'统一日照.blend'),compress=True)
