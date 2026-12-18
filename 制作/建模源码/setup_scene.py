from core import *
s=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='红果园 | A Beijing Autumn'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24
s.frame_end=3576;s.render.engine='CYCLES'
s['art_credit']='GPT 6.3 astra'
s['coordinates']='X east | Y north | Z up | metres'
s.world=bpy.data.worlds.new('燕都 · 秋空')
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/_archive/base.blend')
print(s.name,s.frame_end)
