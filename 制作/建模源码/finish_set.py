"""Assemble corrections on top of the proven v2 scene. No base-stage overwrite here."""
import bpy,sys,os,json,time,importlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from edit import shots
S=bpy.context.scene
assert S.get('film_finish') and len(S.timeline_markers)==34
target=os.getenv('LOCATION','hero_release')
mods=['shoreline','lakeflora','autumnfinish','geo_correct','gatefinish','auditorium','district']
if os.getenv('ONLY'):mods=os.environ['ONLY'].split()
for q in mods:
    t=time.time()
    print('APPLY',q,len(S.objects),flush=True)
    layer=importlib.import_module(q)
    layer.build()
    bpy.context.view_layer.update()
    print('ADDED',q,len(S.objects),round(time.time()-t,3),flush=True)
S['修正']=' · '.join(mods)
S['明湖']='爱知亭坐标校准至 OSM 节点 12497593994，参考 Esri 影像辨识。'
S.frame_set(408)
bpy.context.view_layer.update()
assert len(S.timeline_markers)==34
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'_archive'/(target+'.blend')),compress=True)
print('READY',target,len(S.objects),len(bpy.data.meshes),len(bpy.data.actions),flush=True)
