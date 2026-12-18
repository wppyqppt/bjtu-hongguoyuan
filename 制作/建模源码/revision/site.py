import bpy,sys
from mathutils import Vector
s=bpy.context.scene;y=bpy.data.objects['外壳 · 逸夫教学楼 & 研究生院'];inv=y.matrix_world.inverted()
for f in (913,925,960,1008):
 s.frame_set(f);c=s.camera;print(f,c.location,c.rotation_euler,s.view_settings.exposure)
 for x in [-.3,0,.3]:
  hit,pos,v,i,o,a=s.ray_cast(bpy.context.evaluated_depsgraph_get(),c.location,c.matrix_world.to_quaternion()@Vector((x,0,-1)))
  print(o and o.name,tuple(round(n,1)for n in inv@pos))
for o in s.objects:
 p=inv@o.matrix_world.translation
 if -112<p.x<60 and 12<p.y<46 and -1<p.z<2 and o.dimensions.z>5 and o.dimensions.z<20: print(o.name,tuple(round(j,1) for j in p),round(o.dimensions.z,2))
for m in bpy.data.meshes:
 if '车库 |' in m.name or '学子 | 驻足' in m.name: print(m.name,len(m.vertices))
print([l.name for l in bpy.data.lights if l.type=='SUN'])
