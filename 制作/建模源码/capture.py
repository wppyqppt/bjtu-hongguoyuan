"""Cycles negative. One independent, native-resolution, physically blurred exposure per frame.
Each camera uses one quality preset for its full length, including restarts.
"""
import os,sys,time,json,pathlib,datetime
sys.path.insert(0,os.getcwd())
from photo import *
from edit import shots
root=pathlib.Path(ROOT);arc=root/'_archive';dest=root/'renders'
# A pickup may be shot in an independent bin. No in-progress image is
# promoted into the film until inspection is complete.
bin_path=arc/'refilm' if os.environ.get('RECORD_RAIL')=='1' else None
if os.environ.get('RECORD_STONE')=='1':
    assert not bin_path and pathlib.Path(bpy.data.filepath).resolve()==arc/'stoneface.blend'
    bin_path=arc/'stone'
if os.environ.get('RECORD_HOTEL')=='1':
    assert not bin_path and pathlib.Path(bpy.data.filepath).resolve()==arc/'guest.blend'
    bin_path=arc/'hotel_pickup'
if os.environ.get('RECORD_FANS')=='1':
    assert not bin_path and pathlib.Path(bpy.data.filepath).resolve()==arc/'avenuecast.blend'
    bin_path=arc/'autumn_macro'
if os.environ.get('RECORD_PINE')=='1':
    assert not bin_path and pathlib.Path(bpy.data.filepath).resolve()==arc/'avenuecast.blend'
    bin_path=arc/'pine43'
if bin_path:
    dest=bin_path/'renders'
dest.mkdir(exist_ok=True)
s=bpy.context.scene
negative=(bin_path or arc)/'negative';negative.mkdir(exist_ok=True)
keys=[int(q) for q in sys.argv[sys.argv.index('--')+1:]]
def tune(s,indoor=False):
    config(s,36,100)
    s.cycles.max_bounces=5 if indoor else 4
    s.cycles.diffuse_bounces=3 if indoor else 2
    s.cycles.glossy_bounces=3 if indoor else 2
    s.cycles.transmission_bounces=3
    s.cycles.use_adaptive_sampling=True
    s.cycles.use_animated_seed=False
    s.cycles.denoising_prefilter='ACCURATE'
    s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=5
    s.render.use_motion_blur=True
    s.render.use_file_extension=True
    s.render.use_persistent_data=True
def valid(p):
    if not p.is_file() or p.stat().st_size<65536:return False
    with p.open('rb') as f:
        q=f.read(26)
        if q[:8]!=b'\x89PNG\r\n\x1a\n' or q[16:26]!=b'\0\0\7\x80\0\0\4\x38\x10\2':return False
        f.seek(-12,2)
        return f.read()==b'\0\0\0\0IEND\xaeB\x60\x82'
from negative_settings import preset as exposure
def preset(i):
    options=exposure(i)
    assert s.cycles.max_bounces==options['max_bounces']
    options.update(file=pathlib.Path(bpy.data.filepath).name,source_bytes=os.stat(bpy.data.filepath).st_size)
    return options
def activate(i):
    d=shots[i];remaining=[f for f in range(d['start'],d['end']+1) if not valid(dest/f'{f:04}.png')]
    if not remaining:return
    marker=next(m for m in s.timeline_markers if m.frame==d['start']);s.camera=marker.camera
    assert int(marker.camera.name[:2])==i
    recipe=negative/f'{i:02}.json';v=preset(i)
    if recipe.exists():
        previous=json.loads(recipe.read_text())
        if previous!=v and len(remaining)!=d['end']-d['start']+1:raise ValueError((previous,v))
    recipe.write_text(json.dumps(v,ensure_ascii=False,indent=2))
    s.cycles.samples=v['spp'];s.cycles.adaptive_threshold=v['threshold'];s.cycles.adaptive_min_samples=v['min_spp']
    s.cycles.denoising_use_gpu=v.get('denoising_use_gpu',False)
    s.cycles.denoising_quality='HIGH'
    s.render.image_settings.compression=v.get('png_compression',5)
    s.render.motion_blur_shutter=v['shutter']
    print('CAPTURE',v,'need',len(remaining),flush=True)
    for f in remaining:
        start=time.monotonic()
        s.frame_set(f)
        assert s.camera==marker.camera,(f,s.camera,marker.camera)
        tmp=dest/f'.negative-{f:04}.png'
        s.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        if not valid(tmp):raise RuntimeError(str(tmp))
        os.replace(tmp,dest/f'{f:04}.png')
        seconds=time.monotonic()-start
        now=datetime.datetime.now().isoformat(timespec='seconds')
        with open((bin_path or arc)/'exposures.tsv','a') as log:log.write(f'{i}\t{f}\t{v["spp"]}\t{seconds:.3f}\t{now}\n')
        # This view is only a human-readable copy of the camera log.
        try:
            if not bin_path or bin_path.name in ('stone','hotel_pickup','autumn_macro','pine43'):
                import progress_sheet
                progress_sheet.update()
        except Exception as exc:
            print('SLATE ONLY',str(exc),flush=True)
        print(now,'CUT',i,f,d['end'],'SEC',round(seconds,2),flush=True)
    print('EXPOSED',i,d['name'],flush=True)
assert keys and all(shots[k]['indoor']==shots[keys[0]]['indoor'] for k in keys)
# Exclusive use of the GPU during a matched comparison of two full frames.
import fcntl
device_slot=open(arc/'exposure_slot.lock','a')
fcntl.flock(device_slot.fileno(),fcntl.LOCK_EX)
if bin_path:
    allowed={'stone':{32},'hotel_pickup':{33},'refilm':{19,20},'autumn_macro':{42},'pine43':{43}}
    assert set(keys).issubset(allowed[bin_path.name])
# The camera may wait behind a pickup. A new audited location can be
# approved while waiting, but only for reels with no exposed frames.
if not bin_path:
    assigned={name for name,which in json.loads((root/'schedule.json').read_text()) if set(keys)&set(which)}
    assert len(assigned)==1
    target=arc/(next(iter(assigned))+'.blend')
    if pathlib.Path(bpy.data.filepath).resolve()!=target.resolve():
        import hashlib
        assert target.parent==arc and all(not (negative/f'{i:02}.json').exists() for i in keys)
        assert not any(valid(dest/f'{f:04}.png') for i in keys for f in range(shots[i]['start'],shots[i]['end']+1))
        with target.open('rb')as fp:sha=hashlib.file_digest(fp,'sha256').hexdigest()
        assert sha+'  _archive/'+target.name in (arc/'stage_sha256.txt').read_text().splitlines()
        print('PRE-EXPOSURE APPROVAL',keys,target.name,sha,flush=True)
        bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False)
        s=bpy.context.scene
        assert pathlib.Path(bpy.data.filepath).resolve()==target.resolve()
tune(s,shots[keys[0]]['indoor'])
for i in keys:activate(i)
print('NEGATIVES READY',keys,flush=True)
