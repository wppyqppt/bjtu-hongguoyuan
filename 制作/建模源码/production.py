"""Full native frames, one sampling decision per cut. Run in Blender background."""
import os,sys,time,datetime,statistics,json,math,pathlib
sys.path.insert(0,os.getcwd())
from photo import *
from edit import shots
S=bpy.context.scene
config(S,6,100)
S.cycles.max_bounces=2
S.cycles.diffuse_bounces=S.cycles.glossy_bounces=S.cycles.transmission_bounces=1
S.render.image_settings.compression=6
S.render.image_settings.color_depth='8'
S.render.use_file_extension=True
out=pathlib.Path(ROOT,'renders');out.mkdir(exist_ok=True)
history=pathlib.Path(ROOT,'_archive/times.tsv')
planning=pathlib.Path(ROOT,'_archive/render_plan.json')
targets={k:v for k,v in shots.items() if not v['indoor']}
active=list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else []
if active:targets={k:v for k,v in targets.items() if k in active}
hardlimit=os.environ.get('RENDER_UNTIL','2026-12-14T17:04:00+00:00')
stop=datetime.datetime.fromisoformat(hardlimit).timestamp()
if time.time()>stop-30:stop=None
samples=int(os.getenv('SAMPLES','0'))
plan=json.loads(planning.read_text()) if planning.exists() else {}
def valid(p):
    if not p.exists() or p.stat().st_size<32000:return False
    with open(p,'rb') as f:
        f.seek(-12,2)
        return f.read()==b'\0\0\0\0IEND\xaeB\x60\x82'
remain={k:[f for f in range(v['start'],v['end']+1) if not valid(out/f'{f:04}.png')] for k,v in targets.items()}
left=sum(map(len,remain.values()))
def economy():
    data=[]
    for l in history.read_text().splitlines()[-1350:] if history.exists() else []:
        try:
            i,f,n,t=l.split();i,n,t=int(i),int(n),float(t)
            if i in targets and 1.2<t<18:data.append((i,n,t))
        except ValueError:continue
    if len(data)<15:return 1.25,.805
    estimates=[(t-1.25)/n for i,n,t in data]
    eff=.53*statistics.median(estimates)+.47*statistics.median(estimates[-150:])
    return 1.25,max(.25,eff)
def allocation(k):
    if samples:return samples
    if str(k) in plan and len(remain[k])<targets[k]['end']-targets[k]['start']+1:return int(plan[str(k)]['samples'])
    if not stop:return 8
    cost,slope=economy()
    budget=(stop-time.time()-65)/max(1,left)
    quality={1:.92,2:1.03,5:1.05,6:.98,7:.87,8:1.07,15:.94,19:1.08,20:1.15,21:1.05,23:1.04,24:1,28:1.01,29:1.08,30:1.03,36:.9,38:.89,39:.93,41:1.04,42:1.21,44:1.06,45:.94}
    if not history.exists():return 6
    return max(3,min(14,int(.41+(budget-cost)/slope*quality.get(k,1))))
for i,v in targets.items():
    if not remain[i]:continue
    marker=next(m for m in S.timeline_markers if m.frame==v['start'])
    S.camera=marker.camera
    n=allocation(i);S.cycles.samples=n
    plan[str(i)]={'samples':n,'seconds_per_frame':round((stop-time.time())/left,4) if stop else None,'source':bpy.path.basename(bpy.data.filepath),'filename':v['name']}
    planning.write_text(json.dumps(plan,ensure_ascii=False,indent=2))
    print('SHOT',i,plan[str(i)],'REMAIN',left,flush=True)
    for f in remain[i]:
        started=time.monotonic()
        S.frame_set(f)
        assert S.camera==marker.camera,(i,f,S.camera)
        p=out/f'{f:04}.png'
        # Publish only when all scanlines and IEND are on disk.
        tmp=out/f'.draft-{f:04}.png'
        S.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        if not valid(tmp):raise ValueError(str(tmp))
        os.replace(tmp,p)
        dur=time.monotonic()-started
        with history.open('a') as l:l.write(f'{i}\t{f}\t{n}\t{dur:.3f}\n')
        left-=1
        print('FRAME',i,f,n,round(dur,2),'REMAIN',left,flush=True)
print('ALL EXTERIORS RENDERED',flush=True)
