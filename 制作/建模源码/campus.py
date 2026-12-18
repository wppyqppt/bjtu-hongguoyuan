import sys,os,time,json
sys.path.insert(0,os.getcwd())
from climate import *
import geo,arch,grove,meadow,direct_cameras
s=bpy.context.scene;sun=sky(s);config(s,7,100)
s.cycles.use_denoising=True
s.render.image_settings.compression=8
for module in (geo,arch,grove,meadow):
    print('BUILD',module.__name__,flush=True);t=time.time();module.build()
    print('FINISH',module.__name__,round(time.time()-t,2),len(s.objects),flush=True)
if os.getenv('INCLUDE_ASSETS','1')=='1':
    import assets
    assets.build()
else:
    import assets
    assets.palette();assets.monuments()
if os.getenv('INCLUDE_EAST','1')=='1':
    import east
    east.build()
import ornaments
ornaments.build()
import frontage,rooftops,cityfill
frontage.build();rooftops.build();cityfill.build()
import late_light
late_light.build(s,sun)
direct_cameras.build();aerial(s,.37);fill(s)
s.name='红果园 | 外景 34'
s['GIS']='WGS84 116.33689695 E, 39.95047325 N'
bpy.context.view_layer.update()
for block in bpy.data.screens:
    for area in block.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.clip_start=.3;v.clip_end=7000;v.region_3d.view_distance=635;v.region_3d.view_location=(-75,-85,0)
            v.region_3d.view_rotation=Vector((.51,1,-.93)).to_track_quat('-Z','Y')
            v.shading.color_type='MATERIAL';v.overlay.show_extras=False
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/_archive/'+os.getenv('CAMPUS_FILE','campus')+'.blend',compress=True)
print('SAVED',len(s.objects),len(bpy.data.materials),len(bpy.data.meshes),len(s.timeline_markers))
