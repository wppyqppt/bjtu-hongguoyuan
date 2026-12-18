from pathlib import Path
import bpy,mathutils,sys,json,math
from mathutils import Vector
R=Path.cwd();D=R/'_archive/revision'
s=next(z for z in bpy.data.scenes if z.name.startswith('01 '))
bpy.context.window.scene=s
o=s.objects
g=o['外壳 · 北京交通大学综合体育馆'];y=o['外壳 · 逸夫教学楼 & 研究生院']
assert s.unit_settings.scale_length==1 and y['地上层数']==8
assert len(s.timeline_markers)==45
assert len([x for x in o if x.name.startswith('逸夫 · 银字')])==5
assert not [x for x in o if x.name.startswith('题字 · 逸夫教学楼')]
co=bpy.data.collections['综合体育馆 · 西篮南网东排']
baskets=0
report={}
for prefix,n in [('综合馆西 · 半场 ',7),('综合馆西 · 全场',1),('综合馆南 · 网球 ',6),('综合馆东 · 排球 ',2)]:
 objs=[x for x in co.objects if x.name.startswith(prefix)]
 assert len(objs)==n
 for x in objs:
  assert x in list(s.objects) and not x.hide_render
  assert all(math.isfinite(v) for p in x.bound_box for v in p)
  if prefix.startswith('综合馆西'):
   idx=next(j for j,m in enumerate(x.data.materials) if '篮圈' in m.name)
   pts=[x.matrix_world@v.center for v in x.data.polygons if v.material_index==idx]
   baskets+=1 if '半场' in prefix else 2
   assert 3.14<max(p.z for p in pts)<3.25
 report[prefix.strip()]=n
report['篮架']=baskets;assert baskets==9
report['银字']=[v.data.body for v in o if v.name.startswith('逸夫 · 银字')]
report['逸夫楼局部高程']=[round(y.scale.z*v,2) for v in [min(p[2] for p in y.bound_box),max(p[2] for p in y.bound_box)]]
report['场景']={x.name:x.frame_end for x in bpy.data.scenes}
old=s.frame_current;dists=[]
for f in range(913,1009,4):
 s.frame_set(f)
 c=s.camera
 assert c==next(m.camera for m in s.timeline_markers if m.frame==913)
 hit,p,n,i,mesh,a=s.ray_cast(bpy.context.evaluated_depsgraph_get(),c.location,c.matrix_world.to_quaternion()@Vector((0,0,-1)))
 assert hit and '逸夫' in mesh.name,(f,mesh)
 dists.append((p-c.location).length)
report['镜头13中心射线最短命中距离']=min(dists)
s.frame_set(old)
report['物件数']=len(s.objects)
report['材质数']=len(bpy.data.materials)
print('AUDITED',report,flush=True)
(D/'mesh.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
