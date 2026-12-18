"""A 24-frame motion clip on a bounded NLA strip for each student in the crowd.
Preserves every original pose at every exposed integer frame, even outside the take.
Prevents retracing all 12 poses in the shutter interval at a cycle seam.
"""
import bpy,math,json
from pathlib import Path
from mathutils import Vector as V
from edit import takes
TAG='连续步相 · 24 帧'
NUMBERS={4,5,7,8,23,24,41}
def targets():
 ref=json.loads(Path('_archive/stride/measure.json').read_text())
 return {k:v for k,v in ref.items()if v['jump_frames']and v['id'] in NUMBERS}
def build():
 S=bpy.context.scene
 t=targets()
 assert len(t)==22
 for n,v in t.items():
    o=S.objects[n]
    if TAG in o:continue
    k=o.data.shape_keys
    assert k and not k.use_relative and len(k.key_blocks)==13 and k.users==1
    assert v['seam_max_m']<.00001
    a=int(v['start'][0]);b=int(v['end'][0])
    assert a==takes[v['id']]['start']-2 and b==takes[v['id']]['end']+2
    ad=k.animation_data;act=ad.action;slot=ad.action_slot
    curves=act.layers[0].strips[0].channelbag(slot).fcurves
    assert len(curves)==1 and not ad.nla_tracks
    fc=curves[0];assert fc.data_path=='eval_time' and not fc.modifiers
    assert all(abs(fc.evaluate(f)-((f-a)%24)*5)<.001 for f in range(a,b+1))
    fc.keyframe_points.clear()
    for f,y in ((a,0.),(a+24,120.)):
        h=fc.keyframe_points.insert(f,y,options={'FAST'});h.interpolation='LINEAR'
    fc.update()
    ad.action=None
    tr=ad.nla_tracks.new();tr.name=TAG
    st=tr.strips.new(n+' · 一周期',a,act)
    st.action_slot=slot;st.extrapolation='HOLD';st.blend_type='REPLACE'
    st.use_auto_blend=False;st.repeat=(b-a)/24
    st.name=n+' · 单车踏频' if '骑行'in n else n+' · 左右步'
    o[TAG]=[a,b]
 return sorted(t)
