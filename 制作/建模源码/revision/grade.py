from pathlib import Path
import cv2 as cv,numpy as np,sys,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from revision.region import crop,bounds
from edit import shots
from picture import photo,finish,encoder,verify,stamp
W=R/'_archive/revision/rolls';D=R/'post/实景校正版'
def revised(k,f):
 b=crop(k,f)
 if b is None:return photo(k,f)
 z=cv.imread(str(W/str(k)/f'{f:04}.png'),-1)
 assert z is not None and z.dtype==np.uint16
 if k not in bounds:return z
 x,X,y,Y=b;assert z.shape==(Y-y,X-x,3),(k,f,z.shape,b)
 raw=photo(k,f)
 mask=np.ones(z.shape[:2],np.float32)
 t=np.linspace(0,1,38,dtype=np.float32)
 t=t*t*(3-2*t)
 if x>0:mask[:,:38]*=t
 if X<1920:mask[:,-38:]*=t[::-1]
 if y>0:mask[:38]*=t[:,None]
 if Y<1080:mask[-38:]*=t[::-1,None]
 reg=raw[y:Y,x:X]
 reg[:]=z*mask[:,:,None]+reg*(1-mask[:,:,None])
 return raw
def still(k,f):
 z=finish(k,f,revised(k,f),None,False)
 cv.imwrite(str(D/f'{k:02} {shots[k]["name"]}.jpg'),(z//257).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,96])
def grade(k):
 d=shots[k];file=D/f'素材/{k:02}.mov';part=file.with_suffix('.part.mov')
 if file.exists():return
 for fast in [True,False]:
  proc=encoder(k,part,fast)
  try:
   for f in range(d['start'],d['end']+1):
    out=finish(k,f,revised(k,f),None,False)
    proc.stdin.write(memoryview(out).cast('B'))
   proc.stdin.close();assert proc.wait()==0
   v=verify(part,d['end']-d['start']+1);assert v['tags']['timecode']==stamp(d['start'])
   part.replace(file);print('checked',file,flush=True);return
  except Exception:
   if proc.poll()is None:proc.terminate()
   proc.wait()
   if not fast:raise
if __name__=='__main__':
 for key in sys.argv[1:]:
  if ':' in key:still(*map(int,key.split(':')))
  else:grade(int(key))
