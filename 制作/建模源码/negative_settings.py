"""Conform the physical exposure settings in the 3D master to capture.py.
Verify each recipe against the immutable on-set report once the shot has been recorded.
"""
from pathlib import Path
import json
from edit import shots,OMITTED,cuts
ROOT=Path(__file__).resolve().parent
# Completed rolls and the running 18/35 batch keep the CPU OIDN path.
# These are source shot IDs rather than cut order. The sampling recipe stays identical.
GPU_OIDN=frozenset(cuts).difference({9,10,11,14,17,18,19,20,28,29,30,35,44})
def preset(i):
    indoor=shots[i]['indoor']
    shutter={1:.365,2:.362,3:.296,5:.336,6:.307,7:.207,8:.314,10:.427,12:.323,14:.396,17:.362,19:.347,20:.322,21:.36,22:.365,24:.368,26:.387,28:.396,29:.436,30:.389,31:.447,34:.363,35:.242,36:.341,37:.341,38:.389,39:.32,41:.385,42:.374,43:.399,44:.401,45:.426}.get(i,.369)
    limit={1:30,2:40,3:36,4:40,5:36,7:44,8:40,10:48,11:40,14:40,15:32,18:44,19:40,20:44,22:44,25:44,26:48,28:36,29:38,30:36,34:34,35:48,36:32,37:40,38:32,39:32,40:44,41:40,42:44,43:36,44:38,45:32}.get(i,40 if indoor else 36)
    floor=12 if limit>34 else 10
    noise=.028 if indoor else .031
    if i in [2,4,7,19,20,29,35,37,42]:noise=.026
    if i in [36,38,45]:noise=.034
    if i==41:floor=16;noise=.025

    options=dict(cut=i,title=shots[i]['name'],indoor=indoor,shutter=shutter,spp=limit,threshold=noise,min_spp=floor,
                native_motion=True,width=1920,height=1080,rate=24,bit_depth=16,mode='Cycles Metal',
                max_bounces=5 if indoor else 4,animated_seed=False)
    if i in GPU_OIDN:options.update(denoising_use_gpu=True,denoising_quality='HIGH',png_compression=0)
    return options
def recipe(k,required=False):
    file=ROOT/'_archive/negative'/f'{k:02}.json'
    v=preset(k)
    if file.is_file():
        values=json.loads(file.read_text())
        assert all(v[x]==values[x]for x in v),[k,v,values]
        return values
    if required:raise FileNotFoundError(file)
    return v
def table(strict=False):
    return {i:recipe(i,strict and i in cuts) for i in shots}
def install(s,draft=False):
    from photo import config
    config(s,48,100)
    s.render.use_motion_blur=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16';s.render.image_settings.compression=5
    s.render.use_file_extension=True;s.render.use_persistent_data=True
    c=s.cycles
    c.use_adaptive_sampling=True;c.use_animated_seed=False
    c.denoising_prefilter='ACCURATE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.transmission_bounces=3;c.denoising_quality='HIGH'
    plans=table(not draft)
    keyed=[];fixed=[]
    for owner,prop,key,default in [(s.render,'motion_blur_shutter','shutter',.348),
            (c,'samples','spp',48),(c,'adaptive_threshold','threshold',.026),
            (c,'adaptive_min_samples','min_spp',12),(c,'max_bounces','max_bounces',5),
            (c,'denoising_use_gpu','denoising_use_gpu',False),(c,'glossy_bounces','extra',3),(c,'diffuse_bounces','extra',3)]:
        if not owner.bl_rna.properties[prop].is_animatable:
            setattr(owner,prop,default);fixed.append(prop)
            continue
        for i,d in shots.items():
            v=plans[i]
            value=(3 if v['indoor'] else 2) if key=='extra' else v.get(key,default)
            setattr(owner,prop,value)
            ok=owner.keyframe_insert(data_path=prop,frame=d['start'],group='每镜曝光')
            assert ok,(prop,i)
        keyed.append(owner.path_from_id(prop))
    ad=s.animation_data
    if ad is not None:
        for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
            if fc.data_path in keyed or fc.data_path=='view_settings.exposure':
                for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
    print('EXPOSURE KEYS',keyed,'FIXED',fixed,flush=True)
    s['曝光键']=','.join(keyed);s['固定参数']=','.join(fixed)
    s['时基']='每秒 24 帧，实体快门，单帧原生输出。第 7 镜共 72 帧。'
    for m in s.timeline_markers:
        i=int(m.name[:2]);v=plans[i]
        m.camera['放映版']=('第 %02d 镜 · 帧 %d–%d' % (cuts[i]['ordinal'],cuts[i]['start'],cuts[i]['end'])) if i in cuts else '保留机位 · 未入剪'
        m.camera['快门占帧']=v['shutter'];m.camera['最高采样']=v['spp']
        m.camera['自适应阈值']=v['threshold'];m.camera['最少采样']=v['min_spp']
    if not draft:
        (ROOT/'sources/exposures.json').write_text(json.dumps({i:plans[i] for i in cuts},indent=2,ensure_ascii=False))
if __name__=='__main__':
    import sys
    t=table('--check' in sys.argv)
    print('cuts',len(t),'captured or started',sum('file' in v for v in t.values()))
