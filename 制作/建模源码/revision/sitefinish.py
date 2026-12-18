import bpy,math,random
from mathutils import Vector
def build():
 s=bpy.context.scene
 rng=random.Random(918)
 co=bpy.data.collections.new('校正 | 馆外与逸夫楼北路')
 s.collection.children.link(co)
 y=bpy.data.objects['外壳 · 逸夫教学楼 & 研究生院']
 g=bpy.data.objects['外壳 · 北京交通大学综合体育馆']
 for o in list(s.objects):
  p=y.matrix_world.inverted()@o.matrix_world.translation
  if o.name.startswith(('银杏','槭远','槐远','榆远')) and -72<p.x<57 and 18<p.y<35 and o.dimensions.z>5:
   o.scale*=rng.uniform(3.5,6.2)/o.dimensions.z
 def instance(parent,t,x,h,z,r):
  bike=t=='单车'
  me=bpy.data.meshes[('车库 | '+str(rng.randrange(7))) if bike else ('学子 | 驻足'+str(rng.randrange(10)))]
  o=bpy.data.objects.new('课余 · '+t,me);co.objects.link(o);o.parent=parent
  o.rotation_euler.z=r;o.scale=(rng.uniform(.94,1.01),)*3
  o.location=(x,h,z-o.bound_box[0][2]*o.scale.z)
 for start in [-51,-39,-5,12,24,43]:
  for i in range(6):
   if rng.random()<.16:continue
   x=start+i*.79
   if min(abs(x-k) for k in [-41.3,-3.61,7.45,18.35,38.1,51.3])>2:
    instance(g,'单车',x,-38.45+rng.uniform(-.08,.08),.04,1.26+rng.uniform(-.16,.16))
 for x,h in [(-29,-39.8),(-23,-39.8),(-22.3,-39.2),(4,-39.7),(3.25,-39.6),(28,-39.3),(35,-39.8)]:
  instance(g,'同学',x,h,.04,rng.random()*6)
 for x in [-47,-41,-22,24,31,37]:
  for j in range(4):instance(y,'单车',x+j*.84,14.92,.04,1.46+rng.uniform(-.15,.15))
 # Cool diffuse sky return on north-facing brick.
 data=bpy.data.lights.new('北立面 · 天空反射','AREA');data.shape='RECTANGLE';data.size=88;data.size_y=31;data.energy=47000;data.color=(1,.94,.89)
 o=bpy.data.objects.new(data.name,data);co.objects.link(o)
 o.location=y.matrix_world@Vector((-15,43,29));o.rotation_euler=((y.matrix_world@Vector((-15,7,15)))-o.location).to_track_quat('-Z','Y').to_euler()
 for attr in ['visible_glossy','visible_transmission','visible_volume_scatter']:
  if hasattr(o,attr):setattr(o,attr,False)
 for key,h in [('银杏',4.5),('银杏.048',5.8),('银杏.049',6.3),('银杏.184',5.4),('槭.002',4.9),('银杏.017',6.1),('银杏.018',6.4)]:
  o=s.objects[key];o.scale*=h/o.dimensions.z
 for t,a,h in [(-53.54,2,.61),(-53.56,2.8,.61),(-54.96,-6,.61),(-58,4.1,.083),(-59,3.8,.083)]:
  instance(y,'同学',t,a,h,rng.random()*6)
 for n in ('路灯.037','路灯.025'):
  o=s.objects[n];o.location+=Vector((0,2.2,0))
