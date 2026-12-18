from soundstage import *
import re,json,functools,os
from song import events,score_files
from collections import Counter
root=Path('sources/samples')
tuning=root/'tuning.json'
rng=np.random.default_rng(903)
continuous=('strings','cello','horn','flute')
percussion={'soft':'BDrumNewhit_v2','deep':'BDrumNewhit_v5','chimes':'BellTree','swell':'susp_hit','timp':'Timpani1'}
def calibrate():
    if tuning.exists():return json.loads(tuning.read_text())
    items=[]
    for path in sorted(root.glob('*/*.wav')):
        unit=path.parent.name
        data,sr=sf.read(path,always_2d=True,dtype='float32')
        x=data.mean(axis=1)
        k=sr//100;z=x[:(len(x)//k)*k].reshape(-1,k)
        vol=np.sqrt(np.mean(z**2,axis=1));vol/=vol.max()
        onset=np.where(vol>.12)[0][0]/100
        stroke=''
        base=60;bias=0
        if unit!='perc':
            g=re.search(r'_([A-G])(#?)([0-9])',path.name)
            base=12*(int(g[3])+1)+[9,11,0,2,4,5,7][ord(g[1])-65]+int(g[2]=='#')+(12 if unit not in ['piano','harp'] else 0)
            f=440*2**((base-69)/12);a=round((onset+.027)*sr);N=131072
            segment=x[a:a+round(sr*1.4)];spec=abs(np.fft.rfft(segment*np.hanning(len(segment)),N))
            cents=np.arange(-48,49);hz=f*2**(cents/1200);H=1 if unit=='glock' else 6
            axis=np.arange(len(spec))*sr/N
            score=sum(np.interp(hz*i,axis,spec)/np.sqrt(i) for i in range(1,H+1))
            bias=float(cents[np.argmax(score)])
        elif unit=='perc':stroke=next(name for name,part in percussion.items() if path.stem.startswith(part))
        if unit=='piano':stroke='pp' if '_pp_' in path.stem else 'mf'
        items.append(dict(file=str(path),instrument=unit,onset=float(onset),pitch=int(base),cents=bias,variant=stroke))
    tuning.write_text(json.dumps(items,indent=1))
    return items
bank=calibrate()
# The stereo G4/C5/G5 recordings cancel in a mono fold. Symmetric, bounded
# time correction retains the real room width without moving note onsets.
PIANO_PHASE={s['file']:{67:38,72:-25,79:-24}[s['pitch']] for s in bank
             if s['instrument']=='piano' and s['pitch'] in (67,72,79)}
@functools.lru_cache(maxsize=19)
def sample(path):
    raw,sr=sf.read(path,dtype='float32',always_2d=True)
    if raw.shape[1]<2:raw=np.repeat(raw,2,axis=1)
    if path in PIANO_PHASE:
        lag=PIANO_PHASE[path]
        assert sr==44100 and raw.shape[1]==2
        buf=np.zeros_like(raw)
        offset=abs(lag)//2;remainder=abs(lag)-offset
        k=0 if lag>0 else 1
        buf[:-offset,k]=raw[offset:,k]
        buf[remainder:,1-k]=raw[:-remainder,1-k]
        raw=buf
    return raw,sr
# nominal RMS at unity performance. Balance places woodwind slightly left of centre.
gains={'piano':.103,'flute':.102,'harp':.075,'strings':.072,'cello':.078,'horn':.077,'pizz':.094,'spicc':.086,'glock':.061,'soft':.146,'deep':.149,'chimes':.064,'timp':.088,'swell':.082}
seat={'piano':-.038,'harp':-.406,'flute':.157,'strings':-.31,'cello':.318,'horn':.144,'pizz':.342,'spicc':-.268,'glock':.39,'soft':-.11,'deep':-.014,'chimes':-.283,'timp':.201,'swell':.112}
send={'piano':.256,'harp':.285,'flute':.384,'strings':.35,'cello':.264,'horn':.4,'pizz':.217,'spicc':.293,'glock':.36,'perc':.267}
bands={'piano':(35,13200),'flute':(164,9700),'harp':(62,12800),'strings':(140,11800),'cello':(53,9000),'horn':(69,8700),'pizz':(49,7400),'spicc':(156,9400),'glock':(433,8200),'perc':(31,11900)}
def play(event):
    unit=event['inst'];pitch=event['pitch'];v=event['power'];t=event['on'];dur=event['len']
    variant=event.get('kind','')
    if unit=='piano':variant='mf' if v>.505 else 'pp'
    choices=[x for x in bank if x['instrument']==unit and x['variant']==variant]
    item=min(choices,key=lambda s:abs(s['pitch']-pitch))
    key=unit if unit!='perc' else variant
    raw,sr=sample(item['file'])
    # Vary the contact and section intonation, never quantize natural vibrato away.
    spread=2.9 if unit in continuous else 1.38
    shift=(pitch-item['pitch']-.01*item['cents']*(.69 if unit in continuous else .88)) if unit!='perc' else event.get('shift',0)+(-3.37 if key=='timp' else 0)
    shift+=rng.normal()*.01*spread
    rate=2**(shift/12.)
    on=item['onset'] if unit!='perc' else 0
    tol=.073 if unit in continuous else .015
    cut=max(0,on-tol)
    if unit in ('cello','strings') and dur<1.63:cut+=min(.18,.119+(1-dur)*.136)
    if unit in continuous:
        cut+=rng.random()*(.076 if unit!='strings' else .137)
    attack=min(dur*.22,{'cello':.167,'flute':.068,'horn':.133,'strings':.26}.get(unit,.0022))
    if event.get('shape')=='pad':attack=min(dur*.33,.433)
    release={'piano':.39,'harp':.502,'spicc':.154,'pizz':.22,'glock':.52,'perc':.31,'flute':.112,'cello':.182,'strings':.257,'horn':.191}[unit]
    if key=='swell':dur=3.12;release=.93
    if key=='chimes':dur=2.98;release=.77
    if key=='timp':dur=1.2;release=.68
    if key=='deep':dur=1.86;release=.65
    duration=dur+release*.74
    k=round(sr*cut);size=int(sr*rate*duration+.5)
    x=soxr.resample(raw[k:k+size],sr*rate,SR,quality='HQ')
    if len(x)<220:return None
    # Preserve natural decay of struck strings and control the string desk envelopes.
    if unit in continuous:
        tt=np.linspace(0,1,len(x),dtype='float32')
        x*=((.87+.21*np.sin(np.pi*tt))*(1+.029*np.sin(tt*8.2+rng.random()*4)))[:,None]
        g=rms(x[:round(SR*3.57)])
    else:
        g=rms(x[:int(SR*({'piano':.322,'spicc':.157,'pizz':.173,'perc':.264}.get(unit,.245)))])
        if key in ('swell','chimes'):g=rms(x)
        if key in ('deep','soft'):g=rms(x[:int(SR*.172)])
    v*=np.clip(1+rng.normal()*.043,.884,1.127)
    if pitch>72 and unit in ('piano','spicc','flute','strings','harp'):v*=max(.6,1-.0168*(pitch-72))
    if unit=='piano' and pitch<43:v*=1.14
    if key=='glock':v*=.78
    peak=np.max(abs(x))
    x*=min(gains[key]*v/max(.0000008,g),(.341 if unit!='perc' else .52)/max(.00001,peak))
    ramp(x,attack,release)
    p=seat[key]+rng.uniform(-.034,.034)
    if unit=='piano':p+=(pitch-58)*.0043
    if unit=='strings':p+=.123*(1-event.get('part',1))
    phase=0.0 if unit=='perc' else rng.uniform(-.009,.011) if unit in ('piano','harp','pizz','spicc') else rng.uniform(-.026,.027)
    time=t-(min(on,tol)/rate if cut<=on else 0)+phase
    if unit in continuous:time-=attack*.48
    played=pan(x,p,.85 if unit in ['piano','strings','cello','harp'] else .53)
    if item['file'] in PIANO_PHASE:played*=10**(-.78/20)
    return time,played
def mixdown(events=events,markers=None,folder=Path('audio'),duration=149,dest=Path('_archive/orchestra')):
    if markers is None:score_files()
    else:score_files(events,markers,folder,duration)
    def new_bus():return np.zeros((duration*SR,2),dtype='float32')
    dry=new_bus();wet=new_bus();dest.mkdir(exist_ok=True,parents=True)
    for ins,cnt in Counter(q['inst'] for q in events).items():
        bus=new_bus()
        for event in events:
            if event['inst']!=ins:continue
            clip=play(event)
            if clip:lay(bus,*clip)
        bus=filterhz(bus,*bands[ins],order=2)
        dry+=bus;wet+=bus*send[ins]
        if os.getenv('INSTRUMENT_STEMS','1')=='1':save(ins+'.flac',bus,dest)
        print(ins,cnt,round(rms(bus),5),round(float(np.max(abs(bus))),3),flush=True)
        del bus
    dry+=room(wet,1.18,2.07,.021,647)
    del wet
    dry=filterhz(dry,31,17700,order=2)
    dry=dynamics(dry,ratio=1.72,level=-23.2,knee=6.3,attack=.041,release=.344)
    dry=ramp(dry,.11,2.07)
    dry=level(dry,-19.4,-2.2)
    report('music',dry);save('score.wav',dry,folder)
if __name__=='__main__':mixdown()
