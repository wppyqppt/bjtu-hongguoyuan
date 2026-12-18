"""Rephotograph one shot out of a saved copy of 红果园.blend.

One invocation renders one clean plate OR one full native camera roll in a new
directory. This command never saves the Blender file, changes the main cut, or
reuses the original camera queue. See ../README.md for examples.
"""
from pathlib import Path
import csv,sys,json,os,subprocess,time,argparse,datetime
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from edit import shots
shots[5]=dict(shots[5],end=696,name='思源楼至图书馆')
def studio_only(s):
    # Do not touch the camera, interior lights, compositor, World or interior sets.
    # This runs in the temporary Blender process and is never saved to the project.
    labels=('西区建筑与地标','东区核心片区','道路 · 植被 · 明湖','器物与行人','城市背景')
    names=[f'{letter}  |  {label}'for letter,label in zip('ABCDE',labels)]
    groups={sub.name:sub for sub in s.collection.children}
    required=names+['F  |  室内 · 八组独立布景','G  |  日光与摄影机']
    if any(n not in groups for n in required):
        raise RuntimeError('找不到主工程的完整 A 至 G 集合，请检查集合名称。')
    for name in names:groups[name].hide_render=True
    return names
def worker(record):
    import bpy
    r=json.loads(record.read_text())
    assert Path(bpy.data.filepath).resolve()==Path(r['project']).resolve()
    s=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
    bpy.context.window.scene=s
    i=r['shot'];d=shots[i]
    cam=next(t.camera for t in s.timeline_markers if t.frame==d['start'])
    if r.get('studio_only'):
        if not d['indoor']:raise ValueError('仅室内镜头支持隐藏外景')
        r['excluded_sets']=studio_only(s)
        print('STUDIO',i,'HIDDEN IN MEMORY',r['excluded_sets'],flush=True)
    s.render.use_sequencer=False
    s.render.engine='CYCLES';s.render.use_motion_blur=True
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
    s.render.resolution_percentage=50 if r['proof'] else 100
    s.render.use_border=False;s.render.use_crop_to_border=False
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16';s.render.image_settings.compression=5
    s.render.use_file_extension=True;s.render.use_persistent_data=True
    if r['device']=='metal':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL'
        devices=prefs.get_devices_for_type('METAL')
        for dev in devices:dev.use=dev.type=='METAL'
        if not any(dev.type=='METAL'and dev.use for dev in devices):raise RuntimeError('Metal unavailable. Select --device cpu.')
        s.cycles.device='GPU'
    else:s.cycles.device='CPU'
    if r['proof']:
        a=s.animation_data
        if a and a.action:
            for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
                if fc.data_path=='cycles.samples':fc.mute=True
        s.cycles.samples=5;s.cycles.use_adaptive_sampling=False
    for f in range(r['start'],r['end']+1):
        s.frame_set(f)
        if i==5:cam=s.camera
        if s.camera!=cam:raise RuntimeError('The saved camera cuts differ from edit.py at frame '+str(f))
        name=record.parent/'frames'/f'{f:04}.png'
        tmp=name.with_suffix('.writing.png')
        s.render.filepath=str(tmp);tic=time.monotonic()
        if r['proof']:assert s.cycles.samples==5
        if f==r['start']:
            r['settings']={'version':bpy.app.version_string,'camera':cam.name,'lens':cam.data.lens,'sensor_width':cam.data.sensor_width,'exposure':s.view_settings.exposure,'shutter':s.render.motion_blur_shutter,'spp':s.cycles.samples,'denoising_use_gpu':s.cycles.denoising_use_gpu,'threshold':s.cycles.adaptive_threshold,'motion_blur':s.render.use_motion_blur,'render_scale':s.render.resolution_percentage}
            record.write_text(json.dumps(r,ensure_ascii=False,indent=2))
        result=bpy.ops.render.render(write_still=True,scene=s.name)
        if 'FINISHED'not in result or not tmp.exists():raise RuntimeError(str(f))
        with tmp.open('rb')as fp:
            hdr=fp.read(26)
            assert hdr[24:26]==b'\x10\x02'
            assert (int.from_bytes(hdr[16:20],'big'),int.from_bytes(hdr[20:24],'big'))==((960,540)if r['proof']else(1920,1080))
            fp.seek(-8,2);assert fp.read()==b'IEND\xaeB`\x82'
        tmp.replace(name)
        print('PICKUP',i,f,round(time.monotonic()-tic,2),flush=True)
def finish_take(record):
    from picture import stamp,verify,encoder
    from color_tags import tagged
    from look import finish
    import cv2 as cv
    r=json.loads(record.read_text());o=record.parent;i=r['shot'];a,b=r['start'],r['end']
    if i==5:import continuous
    def frame(f):
        raw=cv.imread(str(o/'frames'/f'{f:04}.png'),cv.IMREAD_UNCHANGED)
        if r['proof']:raw=cv.resize(raw,(1920,1080),interpolation=cv.INTER_CUBIC)
        result=finish(8 if i==5 and f>=601 else i,f,raw,None,False)
        if r['proof']:result=cv.resize(result,(960,540),interpolation=cv.INTER_AREA)
        return result
    if b==a:
        path=o/('构图参考.png'if r['proof']else '调色单帧.png')
        assert cv.imwrite(str(path),frame(a))
    else:
        assert not r['proof']and a==shots[i]['start']and b==shots[i]['end']
        path=o/f'{i:02}.mov';tmp=o/f'{i:02}.writing.mov'
        for fast in [True,False]:
            proc=encoder(i,tmp,fast)
            try:
                for f in range(a,b+1):proc.stdin.write(memoryview(frame(f)).cast('B'))
                proc.stdin.close()
                if proc.wait():raise RuntimeError('ProRes encoding failed')
                v=verify(tmp,b+1-a)
                assert tagged(v) and v['tags']['timecode']==stamp(a)
                tmp.replace(path);break
            except (RuntimeError,AssertionError,BrokenPipeError):
                if proc.poll()is None:proc.terminate()
                proc.wait()
                if not fast:raise
    r['result']=path.name
    r['timecode_in']=stamp(a);r['timecode_out']=stamp(b+1)
    record.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    print('NEW TAKE',path,flush=True)
def main():
    ap=argparse.ArgumentParser(description='从保存过的三维工程补拍。输出另存于 输出/补拍。')
    with (ROOT.parent/'素材/摄影与剪辑.csv').open(encoding='utf-8-sig') as fp:
        available=sorted(int(r['镜头'][:2]) for r in csv.DictReader(fp))
    ap.add_argument('shot',type=int,choices=available)
    ap.add_argument('--project',type=Path,default=ROOT.parent/'红果园.blend',help='待拍摄的 .blend 文件')
    which=ap.add_mutually_exclusive_group()
    which.add_argument('--frame',type=int,help='单帧全片帧号，缺省值为镜头中点')
    which.add_argument('--roll',action='store_true',help='拍摄整镜并显影为同时间码 ProRes 422 HQ')
    ap.add_argument('--proof',action='store_true',help='960 × 540 低采样单帧构图')
    ap.add_argument('--studio-only',action='store_true',help='仅室内镜头，补拍时临时隐藏 A 至 E 室外集合，保留窗外环境光')
    ap.add_argument('--device',choices=['metal','cpu'],default=None)
    ap.add_argument('--threads',type=int,default=0)
    arg=ap.parse_args()
    if arg.proof and arg.roll:ap.error('--proof 仅供单帧构图预览')
    if arg.threads<0:ap.error('线程数至少为零')
    project=arg.project.expanduser().resolve(strict=True)
    if project.suffix!='.blend':ap.error('请提供 .blend 文件')
    i=arg.shot;d=shots[i];a,b=d['start'],d['end']
    if arg.studio_only and not d['indoor']:ap.error('--studio-only 仅适用于室内镜头')
    if not arg.roll:
        f=arg.frame if arg.frame is not None else (a+b)//2
        if f<a or f>b:ap.error(f'第 {i} 镜有效帧为 {a} 到 {b}')
        a=b=f
    mode='proof' if arg.proof else 'roll' if arg.roll else 'still'
    day=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    folder=ROOT.parent/'输出'/'补拍'/f'{day}_{i:02}_{mode}'
    folder.mkdir(exist_ok=False,parents=True);(folder/'frames').mkdir()
    request={'project':str(project),'shot':i,'name':d['name'],'start':a,'end':b,'proof':arg.proof,
        'device':arg.device or ('cpu' if arg.proof else 'metal')}
    if arg.studio_only:request['studio_only']=True
    record=folder/'take.json'
    record.write_text(json.dumps(request,ensure_ascii=False,indent=2))
    cmd=[str(ROOT/'work.sh'),str(project),'-t',str(arg.threads), '--python-exit-code','3','-P',str(ROOT/'pickup.py'),'--',str(record)]
    print('NEW FOLDER',folder,flush=True)
    subprocess.run(cmd,cwd=ROOT,check=True)
    finish_take(record)
if __name__=='__main__':
    if 'bpy' in sys.modules and '--' in sys.argv:
        worker(Path(sys.argv[sys.argv.index('--')+1]))
    else:main()
