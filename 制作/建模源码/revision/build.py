from pathlib import Path
import bpy,sys,os,math,importlib,json
from mathutils import Vector
R=Path.cwd();D=R/'revision';sys.path[:0]=[str(D),str(R)]
bpy.ops.wm.open_mainfile(filepath=str(R/'复原基准.blend'),load_ui=False)
s=next(z for z in bpy.data.scenes if z.name.startswith('01 '))
bpy.context.window.scene=s
y=bpy.data.objects['外壳 · 逸夫教学楼 & 研究生院'];matrix=y.matrix_world.copy()
for mod in os.environ.get('MODULES','gym courts yifu sitefinish').split():
 s.frame_set(960)
 print('BUILDING',mod,flush=True)
 importlib.import_module(mod).build()
 bpy.context.view_layer.update()
s.frame_set(960)
c=next(t.camera for t in s.timeline_markers if t.frame==913)
def move(c,a,b,t,u,lens):
 c.animation_data_clear();c.data.animation_data_clear()
 c.data.lens=lens;c.data.dof.aperture_fstop=7.1
 for f in range(913,1009):
  x=(f-913)/95;x=x*.65+.35*x*x*(3-2*x)
  c.location=matrix@Vector(a).lerp(Vector(b),x)
  v=matrix@Vector(t).lerp(Vector(u),x)-c.location
  c.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
  c.data.dof.focus_distance=v.length
  for k in ('location','rotation_euler'):c.keyframe_insert(k,frame=f)
  c.data.dof.keyframe_insert('focus_distance',frame=f)
move(c,(-91,39,13),(-84,45,15),(-42,5,14.35),(-41,6,14.4),26)
s.frame_set(960)
s['实景校正']='逸夫楼 · 参考用户照片 35121f8 与 IMG_3918；综合体育馆与球场 · 体育学院 2025-04-01。施工及实测用途不适用。'
for p in D.glob('*.py'):
 if p.stem in ['gym','courts','yifu','sitefinish','build']:
  txt=bpy.data.texts.new('实景校正 / '+p.name);txt.write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/os.environ.get('TARGET','校正版.blend')),relative_remap=True,compress=False)
print('SAVED_R',len(s.objects),len(bpy.data.materials),flush=True)
