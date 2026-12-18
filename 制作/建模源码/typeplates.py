"""Render reusable transparent title sequences, using a single reference for each hold."""
import json,sys,os,time
from pathlib import Path
import numpy as np, cv2 as cv
from titles import ROOT,card,CAPTIONS
from edit import shots
def render_plate(i,overwrite=False):
    d=shots[i];out=ROOT/'post'/'titles'/('%02d'%i)
    p=out/'index.json';out.mkdir(parents=True,exist_ok=True)
    if not overwrite and p.is_file() and all((out/k).is_file() for k in json.loads(p.read_text())['files']):return
    frames={};at=time.monotonic()
    files=[];t0,t1=d['start'],d['end']
    for f in range(t0,t1+1):
        x=(f-t0)/24.;length=(t1-t0+1)/24
        key=f
        if i==1:
            if 2.315<=x<=3.348:key=t0+60
        elif i==44:
            if 2.255<=x<=3.465:key=t0+60
        elif i==45:
            if 1.361<=x<=3.497:key=t0+62
        else:
            if x<=.176 or x>=min(length-.21,3.45):key=t0
            if 1.464<=x<=min(length-.21,3.45)-.471:key=t0+45
        if key not in frames:
            rgba=card(i,key)
            # Reduce RGB precision in near-transparent feathering to keep portable strip media small.
            q=rgba[...,3];rgba[q==0,:3]=0
            name=f'{key:04}.png'
            if not cv.imwrite(str(out/name),rgba,[cv.IMWRITE_PNG_COMPRESSION,3]):raise RuntimeError(name)
            frames[key]=name
        files.append(frames[key])
    meta={'name':CAPTIONS[i][0],'detail':CAPTIONS[i][1],'shot':i,'first':t0,'last':t1,'files':files}
    p.write_text(json.dumps(meta,ensure_ascii=False,indent=1))
    print(i,len(files),len(frames),'unique',round(time.monotonic()-at,2),flush=True)
if __name__=='__main__':
    ids=list(map(int,sys.argv[1:])) if len(sys.argv)>1 else list(CAPTIONS)
    for idx in ids:render_plate(idx,overwrite=bool(os.getenv('REWRITE')))
