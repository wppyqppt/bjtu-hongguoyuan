"""Native shot pipeline. Only vectors are estimated at reduced scale.
The exposure integration reads the rendered samples of the current 1920 × 1080 canvas.
"""
from pathlib import Path
import cv2 as cv
import numpy as np
import os,time,sys,math,ctypes as ct,subprocess,functools
from scipy.interpolate import PchipInterpolator
from edit import shots
import palette
ROOT=Path(__file__).resolve().parent
lib=ROOT/'__pycache__/film_float.dylib'
lib.parent.mkdir(exist_ok=True)
source=ROOT/'film.cpp'
if not lib.is_file() or lib.stat().st_mtime<source.stat().st_mtime:
    subprocess.check_call(['clang++','-O3','-ffast-math','-std=c++17','-fPIC','-dynamiclib',str(source),'-o',str(lib)])
post=ct.CDLL(str(lib)).grade
post.argtypes=[ct.c_int,ct.c_int]+[ct.c_void_p]*7+[ct.c_float,ct.c_float,ct.c_int,ct.c_void_p]
post.restype=None
cv.setNumThreads(1)
def ptr(x):return x.ctypes.data if x is not None else None
def framefile(f):
    h=ROOT/'renders'/f'{f:04}.png'
    if not h.exists():h=ROOT/'_archive/frames'/f'{f:04}.png'
    return h
def photo(i,f=None,low=False):
    d=shots[i];f=f or (d['start']+d['end'])//2
    p=framefile(f)
    if not p.exists() and low:
        p=next((ROOT/'previews').glob(f'test{i:02}_*.jpg'))
    if not p.is_file():raise FileNotFoundError(str(p))
    x=cv.imread(str(p),cv.IMREAD_COLOR | cv.IMREAD_ANYDEPTH)
    if x is None:raise ValueError('decode '+str(p))
    if low and x.shape[:2]!=(1080,1920):x=cv.resize(x,(1920,1080),interpolation=cv.INTER_CUBIC)
    if x.shape!=(1080,1920,3):raise ValueError('wrong dimensions')
    return x
@functools.lru_cache(maxsize=96)
def curve(trim,exposure,interior):
    # A short, rounded toe and long highlights. Custom trim preserves detail on the misty drone shots.
    abscissa=np.array([0,11,29,57,94,128,161,188,213,236,255])
    values=np.array([5.2,12.1,28.4,57.8,105.5,150,192,221,235,244,250]) if not interior else np.array([5.1,12.2,29.1,57.2,98,137,173,201,222,240,250])
    lookup=PchipInterpolator(abscissa,values)
    x=np.linspace(0.,255.,4081)
    # Anchor hazy shots at grey, opening more dynamic range above and below this pivot.
    amount=min(1,trim/50)
    y=(x-trim*.947)*(1+trim*.00565)*exposure
    y+=trim*.431*(np.clip(x*.008,0,1)**2)
    if trim>=40:y+=9.1*(np.clip(x/155,0,1)**2)
    curve_lut=np.asarray(lookup(np.clip(y,0,255))/255.,'float32')
    curve_lut.flags.writeable=False
    return curve_lut
def downsample(x):
    y=cv.resize(cv.cvtColor(x,cv.COLOR_BGR2GRAY),(480,270),interpolation=cv.INTER_AREA)
    if y.dtype==np.uint16:return cv.convertScaleAbs(y,alpha=1./257)
    if y.dtype==np.float32:return cv.convertScaleAbs(y)
    return y
def vectors(now,adj):
    a,b=downsample(now),downsample(adj)
    dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(1);dis.setPatchSize(8);dis.setPatchStride(3);dis.setGradientDescentIterations(16);dis.setVariationalRefinementIterations(3)
    flow=dis.calc(a,b,None)
    flow=cv.GaussianBlur(flow,(0,0),.66)
    return np.ascontiguousarray(np.moveaxis(flow*4.,2,0),dtype=np.float32)
def finish(i,f,canvas,adj=None,fade=False):
    d=shots[i];params=np.array(palette.values(i,f),dtype=np.float32)
    x=params
    lut=curve(float(x[0]),float(x[1]),d['indoor'])
    if i in (19,20):
        # Retain shadow separation on the dark boiler without desaturating the red wheels.
        density=lut*255.
        lut=lut+(density/(density+9.))*(9.6/255.)*np.exp(-(density/59.)**2)
    h,w=canvas.shape[:2];assert h==1080 and w==1920
    assert canvas.dtype in (np.uint8,np.uint16) and canvas.flags.c_contiguous
    # All sensor values stay in floating point up to the 16-bit display master.
    if canvas.dtype==np.uint16:canvas=np.multiply(canvas,1./257,dtype=np.float32)
    else:canvas=canvas.astype(np.float32)
    if i in (1,45):
        # Edge diffusion on the uppermost 15% only. Keep foreground detail.
        m=int(h*.16)
        fall=np.linspace(1.,0.,m,dtype='float32')[:,None,None]
        fall*=fall*(3-2*fall)
        p=canvas[:m]
        far=cv.GaussianBlur(canvas[:m+14],(0,0),2.62)[:m]
        haze=np.array([184.,182.,180.],np.float32)
        p+=fall*(.32*(far-p)+.11*(haze-p))
    lum=cv.cvtColor(canvas,cv.COLOR_BGR2GRAY)
    ll=cv.resize(lum,(w//4,h//4),interpolation=cv.INTER_AREA).astype(np.float32)
    local=cv.resize(cv.GaussianBlur(ll,(0,0),2.6),(w,h))
    glow=np.maximum(ll-145.,0)/110
    glow*=.53+.47*glow
    bright=cv.resize(cv.GaussianBlur(glow,(0,0),1.94),(w,h))
    broad=cv.resize(cv.GaussianBlur(cv.resize(glow,(w//16,h//16),interpolation=cv.INTER_AREA),(0,0),2.74),(w,h))
    out=np.empty((h,w,3),np.uint16)
    alpha=1.
    if fade:alpha=bookend(f)
    move=vectors(canvas,adj) if adj is not None else None
    shutter={1:.345,2:.372,3:.345,5:.329,7:.34,8:.309,9:.36,11:.329,15:.324,20:.265,24:.365,29:.341,37:.348,41:.429,42:.361,43:.413,45:.345}.get(i,.34)
    if i==7:
        v=(f-d['start'])/(d['end']-d['start'])
        shutter=.34-.071*math.exp(-v*8.)-.028*math.exp(-(1.-v)*12.)
    if move is None:shutter=0.
    post(w,h,*map(ptr,(canvas,local,bright,broad,params,lut,move)),shutter,alpha,f,ptr(out))
    return out
def bookend(f):
    if f<=13:t=(f-1)/12;return t*t*(3-2*t)
    if f>=3560:t=(3576-f)/16;return t*t*(3-2*t)
    return 1.
def test(i,width=1024,composition=True):
    v=shots[i];f=(v['start']+v['end'])//2
    x=photo(i,f,True)
    a=photo(i,f+1) if framefile(f+1).exists() else None
    start=time.monotonic()
    y=finish(i,f,x,a);print(i,round(time.monotonic()-start,3),np.percentile(y[::3,::3,1],[1,50,99]).astype('float32')//257,flush=True)
    y=cv.convertScaleAbs(y,alpha=1/257.)
    if composition:
        from titles import blend,cut,CAPTIONS
        if i in CAPTIONS:y=blend(y,cut(i,f))
    z=cv.resize(y,(width,round(width*9/16)),interpolation=cv.INTER_AREA)
    cv.imwrite(str(ROOT/'previews'/f'grade{i:02}_{f:04}.jpg'),z,[cv.IMWRITE_JPEG_QUALITY,97])
if __name__=='__main__':
    for i in map(int,sys.argv[1:]):test(i,int(os.getenv('LW','1024')),not bool(os.getenv('CLEAN')))
