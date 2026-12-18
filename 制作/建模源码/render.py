import sys,os,time,gc
sys.path.insert(0,os.getcwd())
from photo import *
from edit import shots
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
mode,pct,samples=args[:3]
config(s,int(samples),int(pct))
if os.getenv("CPU_TEST"):s.cycles.device="CPU"
s.render.use_file_extension=True
if mode=='full':
    s.render.image_settings.file_format='PNG';s.render.image_settings.compression=8
if mode=='test':s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
def render(idx):
    d=shots[idx];start,end=d['start'],d['end']
    marker=next(m for m in s.timeline_markers if m.frame==start)
    s.camera=marker.camera
    frames={'proof':[(start+end)//2],'test':[(start+end)//2],'edges':[start,end],'bench':[start,start+1,start+2]}.get(mode,range(start,end+1))
    for f in frames:
        suffix='jpg' if mode=='test' else 'png'
        path=ROOT+('/renders/%04d.png'%f if mode=='full' else f'/previews/{mode}{idx:02}_{f:04}.{suffix}')
        if mode=='full' and os.path.isfile(path) and os.path.getsize(path)>30000:continue
        s.frame_set(f);s.render.filepath=path;t=time.time()
        bpy.ops.render.render(write_still=True)
        print('FRAME',idx,f,s.camera.name,round(time.time()-t,2),flush=True)
        if mode=='full':
            with open(ROOT+'/_archive/times.tsv','a') as l:l.write(f'{idx}\t{f}\t{samples}\t{time.time()-t:.3f}\n')
for k in args[3:]:render(int(k))
