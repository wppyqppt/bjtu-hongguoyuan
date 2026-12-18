"""Resolve source-frame contacts against the final 48 kHz mix and the conductor track."""
import os,math,json,subprocess,csv
from pathlib import Path
import soundfile as sf
import mido
import numpy as np
from edit import shots,cuts,source_frame,cut_at,TOTAL,which_cut
root=Path(__file__).resolve().parent
os.chdir(root)
folder=Path('audio/cut')
def read(p):return json.loads(p.read_text())
def atomic(p,text):
    q=p.with_suffix('.new'+p.suffix);q.write_text(text);q.replace(p)
def inspect():
    score=read(folder/'score.json');cues=read(folder/'foley.json');info=read(folder/'master.json')
    music=mido.MidiFile(folder/'风从上园来.mid')
    assert abs(music.length-TOTAL/24)<1.e-5
    sec=0;markers=[]
    for msg in music:
        sec+=msg.time
        if msg.type=='marker':markers.append((int(msg.text.split()[-1]),round(sec*24+1)))
    assert markers==[(i,d['start']) for i,d in cuts.items()]
    for arg in ('mix.wav','score.wav','campus.wav','foley.wav','stems/MUSIC.flac','stems/FOLEY.flac','stems/AMBIENCE.flac'):
        f=sf.info(folder/arg)
        assert f.channels==2 and f.samplerate==48000 and f.frames==TOTAL*2000 and f.subtype=='PCM_24'
    master,sr=sf.read(folder/'mix.wav',dtype='float32')
    l,r=master.T
    mono=(l+r)*.5
    ratio=float(np.mean(mono**2,dtype='float64')/np.mean(master**2,dtype='float64'))
    coherence=float(np.corrcoef(l,r)[0,1])
    assert coherence>.08 and ratio>.52 and np.isfinite(master).all()
    assert abs(float(info['lufs'])+16.45)<.2 and info['true_peak_dbtp']<-1.39
    assert sum(t[1]=='球拍' for t in cues)==4
    checks=[]
    scene=read(Path('_archive/rally/check.json'))
    assert scene['shot']==35 and len(scene['contacts'])==4
    for orig,(at,label,*k) in zip(scene['contacts'],[e for e in cues if e[1]=='球拍']):
        fr=orig['frame'];pf=cut_at(35,fr)
        audio_sample=round((pf-1.)*2000)
        lag=audio_sample-round(at*48000)
        assert abs(lag)<=1 and orig['error_m']<.0025
        orig.update(program_frame=round(pf,6),program_seconds=at,program_sample=audio_sample)
        checks.append(dict(cue=label,source_frame=fr,frame=round(pf,6),sample=audio_sample,error_samples=lag))
    scene['frame_note']='frame 是 01 摄影帧，program_frame 是 02 放映帧。音频采样点自零计。'
    atomic(Path('sources/geo/羽球对位.json'),json.dumps(scene,ensure_ascii=False,indent=1))
    rows=[]
    for t,name,dur,gain,pan in cues:
        n=round(t*48000)
        f=n//2000+1
        assert 1<=f<=TOTAL
        src=source_frame[f]
        i=which_cut[f]
        assert cut_at(i,src)==f
        rows.append([i,shots[i]['name'],src,f,n,t,dur,name,round(gain,3),str(pan)])
        if name=='世纪钟 · 主音':assert abs(t-66.103)<1.e-7 and i==23
        if name=='世纪钟 · 远处泛音':assert i==45
    with (folder/'声画对照.csv').open('w',encoding='utf-8-sig',newline='')as fp:
        w=csv.writer(fp);w.writerow(['原镜号','镜名','摄影帧','放映帧','起始采样点','时刻 / 秒','直达声时长 / 秒','声音','设计电平 / dB','声像']);w.writerows(rows)
    out=dict(sample_rate=48000,stereo=True,samples=TOTAL*2000,duration_s=TOTAL/24,midi_markers=len(markers),notes=len(score),instruments=len(music.tracks)-1,spot_cues=len(cues),contacts=checks,stereo_correlation=round(coherence,5),mono_to_stereo_power_db=round(10*math.log10(ratio),5),lufs=info['lufs'],true_peak_dbtp=info['true_peak_dbtp'])
    atomic(Path('sources/geo/声画对位.json'),json.dumps(out,ensure_ascii=False,indent=2))
    print('SOUND READBACK',len(markers),len(cues),len(score),len(checks),'contacts',max(abs(d['error_samples'])for d in checks),'samples error',out['mono_to_stereo_power_db'],'dB mono sum attenuation',flush=True)
if __name__=='__main__':inspect()
