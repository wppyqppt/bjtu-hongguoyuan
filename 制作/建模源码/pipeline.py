"""Finite local queue. Do not duplicate an active job."""
import os,subprocess,time,sys,pathlib,fcntl,datetime
from edit import shots
root=pathlib.Path(__file__).resolve().parent;os.chdir(root)
handle=open('_archive/queue.lock','a')
fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
def event(*a):print(datetime.datetime.now().isoformat(timespec='seconds'),*a,flush=True)
def complete(f):
    p=pathlib.Path('renders')/f'{f:04}.png'
    if not p.is_file() or p.stat().st_size<32768:return False
    with p.open('rb') as fp:
        fp.seek(-8,2)
        return fp.read()==b'IEND\xaeB\x60\x82'
def missing(where):
    return [i for i,d in shots.items() if d['indoor']==where and any(not complete(f) for f in range(d['start'],d['end']+1))]
def task(args,label):
    event('RUN',args)
    with open('_archive/'+label+'.log','ab',buffering=0) as log:
        r=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
    event('DONE',label,r.returncode)
pid=int(sys.argv[1]) if len(sys.argv)>1 else None
event('QUEUED',pid,missing(True),len(missing(False)))
while pid and missing(True):
    try:os.kill(pid,0)
    except ProcessLookupError:break
    time.sleep(6)
for indoor in (True,False):
    for retry in range(5):
        ids=missing(indoor)
        if not ids:break
        if indoor:
            for i in ids:
                for f in range(shots[i]['start'],shots[i]['end']+1):
                    p=pathlib.Path('renders')/f'{f:04}.png'
                    if p.exists() and not complete(f):p.replace('_archive/incomplete-'+p.name)
            task(['./work.sh','_archive/indoor.blend','--python-exit-code','2','-P','render.py','--','full','100','8',*map(str,ids)],'indoor')
        else:task(['./work.sh','_archive/hero.blend','--python-exit-code','2','-P','production.py'],'production')
        if missing(indoor):time.sleep(8)
    if missing(indoor):event('INCOMPLETE',missing(indoor))
event('END',missing(True),missing(False))
