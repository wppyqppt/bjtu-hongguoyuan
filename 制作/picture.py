import os,sys,time,subprocess,json,math,fcntl,hashlib
from pathlib import Path
from edit import shots,takes
from look import ROOT,photo,framefile,finish,bookend
import numpy as np
import cv2 as cv
def stamp(frame):
    n=int(frame)-1
    return '%02d:%02d:%02d:%02d'%(n//86400,n//1440%60,n//24%60,n%24)
def inspect(p):
    return json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-show_format','-of','json',str(p)]))
def verify(p,n):
    meta=inspect(p)
    v=next(s for s in meta['streams'] if s['codec_type']=='video')
    assert int(v['nb_frames'])==n and v['width']==1920 and v['height']==1080
    assert v['r_frame_rate']=='24/1' and v['avg_frame_rate']=='24/1'
    assert v['codec_name']=='prores' and v['pix_fmt']=='yuv422p10le'
    assert v['color_space']=='bt709'
    return v
def encoder(i,output,accel=True):
    d=shots[i]
    # Apple ProRes 422 HQ, for frame-accurate editing and compositor interchange.
    codec=['-c:v','prores_videotoolbox','-profile:v','3','-allow_sw','1'] if accel else ['-c:v','prores_ks','-profile:v','3','-vendor','apl0','-threads','2']
    fmt='p210le' if accel else 'yuv422p10le'
    command=['ffmpeg','-nostdin','-v','warning','-y','-filter_threads','1','-f','rawvideo','-pix_fmt','bgr48le','-video_size','1920x1080','-framerate','24','-i','pipe:0','-an','-vf',
      'scale=out_color_matrix=bt709:in_range=full:out_range=limited:flags=bicubic+accurate_rnd+full_chroma_inp,format='+fmt+',setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',*codec,
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','24000','-metadata:s:v:0','timecode='+stamp(d['start']),
      '-metadata','title', '-metadata','comment=Red Fruit Garden · GPT 6.3 astra',str(output)]
    command[command.index('title')]=f"title={i:02}  {d['name']}"
    return subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,bufsize=12*1920*1080)
