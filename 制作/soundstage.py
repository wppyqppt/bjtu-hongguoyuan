"""Shared stereo busses, optical dynamics and early/late room reflections, 48 kHz."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
import soundfile as sf
import scipy.signal as sg
from scipy.ndimage import maximum_filter1d
import math,soxr
from pathlib import Path
SR=48000
DUR=149
N=DUR*SR
def rms(x):
    return float(np.sqrt(np.mean(np.square(x),dtype='float64')+1e-16))
def db(k):return 10**(k/20.)
def todb(x):return 20*np.log10(np.maximum(x,1.e-9))
def filterhz(x,lo=0,hi=0,order=2):
    if lo and hi:mode,c='bandpass',[lo,hi]
    elif lo:mode,c='highpass',lo
    elif hi:mode,c='lowpass',hi
    else:return x
    return sg.sosfilt(sg.butter(order,c,btype=mode,fs=SR,output='sos').astype('float32'),x,axis=0)
def timearray(d):return np.arange(round(d*SR),dtype='float32')/SR
def normalize(x,r=.1):
    return x*(r/max(rms(x),1e-7))
def ramp(x,attack=.008,release=.03):
    a,b=round(attack*SR),round(release*SR)
    if a>0:
        a=min(a,len(x))
        x[:a].T[:]*=np.sin(np.linspace(0,np.pi/2,a,dtype='float32'))**2
    if b>0:
        b=min(b,len(x))
        x[-b:].T[:]*=np.cos(np.linspace(0,np.pi/2,b,dtype='float32'))**2
    return x
def pan(x,p,w=.6):
    # Mid/side width; p can be a vector for moving point sources.
    if x.ndim==1:y=x;side=0.
    else:y=(x[:,0]+x[:,1])*.5;side=(x[:,0]-x[:,1])*(.5*w)
    p=np.asarray(p,dtype='float32');theta=(1+p)*(np.pi*.25)
    return np.stack([(y+side)*np.cos(theta),(y-side)*np.sin(theta)],axis=1)
def lay(mix,t,x,volume=1):
    a=round(t*SR);lo=max(0,-a);b=min(len(x),len(mix)-a)
    if b>lo:mix[a+lo:a+b]+=x[lo:b]*volume
def empty():return np.zeros((N,2),'float32')
def ir(seed,decay=1.95,early=.019):
    rng=np.random.default_rng(seed)
    t=timearray(decay*1.17)
    h=rng.normal(size=len(t)).astype('float32')
    pre=early+rng.random()*.007
    wet=(np.maximum(0,t-pre))
    earlyring=np.exp(-wet*6.9/decay)*np.clip(wet*22,0,1)
    v=h*earlyring
    core=filterhz(v,143,4900,1)
    body=filterhz(h*np.exp(-wet*5.8/decay)*np.clip(wet*18,0,1),129,1360,1)
    out=core+.36*body
    out/=np.linalg.norm(out)
    for j,x in enumerate([.001,.009,.017,.031,.039,.048,.055,.075,.083]):
        out[int((pre+x+rng.uniform(-.0011,.0011))*SR)]+=(.33 if not j else rng.uniform(-.209,.228))
    return out
def room(x,wet=.234,decay=2.,early=.019,seed=114):
    out=np.zeros_like(x)
    for ch in (0,1):
        src=x[:,ch]*.75+x[:,1-ch]*.25
        tmp=sg.oaconvolve(src,ir(seed+ch,decay,early))[:len(x)]
        out[:,ch]=filterhz(tmp,117,5900,1)
    out*=rms(x)*wet/max(rms(out),1.e-7)
    return out
def dynamics(x,ratio=1.5,knee=4,level=-19,attack=.049,release=.28,base=.11):
    # Offline soft-knee stereo bus compressor using the louder 10 ms block.
    L=len(x)//480
    levels=todb(np.sqrt(np.mean(x[:L*480].reshape(L,480,-1)**2,axis=(1,2))+1e-12))
    amount=levels-level
    gain=(1-1/ratio)*np.where(amount<-knee*.5,0,np.where(amount>knee*.5,amount,(amount+knee*.5)**2/(2*knee)))
    mem=0
    for i,q in enumerate(gain):
        a=.01/(attack if q>mem else release)
        mem=mem+(q-mem)*(1-np.exp(-a));gain[i]=mem
    g=np.interp(np.arange(len(x))/480,np.arange(L),10**(-gain/20.)).astype('float32')
    return x*g[:,None]
def loudness(x):
    import pyloudnorm as pyln
    return float(pyln.Meter(SR).integrated_loudness(x))
def level(x,target=-19,cap=-1):
    val=loudness(x)
    peak=float(np.max(np.abs(x)))
    if not np.isfinite(val):raise ValueError('Invalid loudness')
    return x*min(db(target-val),db(cap)/max(peak,.0001))
def report(name,x):
    print(name,'LUFS',round(loudness(x),2),'peak',round(float(todb(np.max(abs(x)))),2),'rms',round(float(todb(rms(x))),1),flush=True)
def save(name,x,path='audio',fmt='PCM_24'):
    p=Path(path)/name;p.parent.mkdir(exist_ok=True,parents=True)
    if not np.isfinite(x).all():raise ArithmeticError(name)
    if np.max(abs(x))>=.99998:print('PEAK WARNING',name,round(float(np.max(abs(x))),4))
    sf.write(p,x,SR,subtype=fmt)
